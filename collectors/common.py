"""공용 헬퍼: 데이터 경로, Parquet 파티션 쓰기, 실행·결측 로그, 프로세스 간 락, 텔레그램.

규칙 (spec §5-2):
- 경로: {CRYPTO_DATA_DIR}/raw/{dataset}/k1=v1/.../kn=vn.parquet  (마지막 키가 파티션 파일명)
- raw 파티션은 덮어쓰기만 한다. append 는 meta/collector_runs, meta/gaps 에만 허용.
- 시각은 UTC epoch ms int64.
"""
from __future__ import annotations

import atexit
import contextlib
import os
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

import polars as pl
import requests

try:  # .env 가 있으면 읽는다(키는 환경변수로만)
    from dotenv import load_dotenv

    load_dotenv()
except Exception:
    pass

DEFAULT_DATA_DIR = "D:/crypto-data"
META_FLUSH_ROWS = 200


def data_dir() -> Path:
    return Path(os.environ.get("CRYPTO_DATA_DIR", DEFAULT_DATA_DIR))


def now_ms() -> int:
    return int(time.time() * 1000)


def today_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


# ---------------------------------------------------------------- parquet 파티션
def _partition_path(root: str, dataset: str, partition: dict[str, str]) -> Path:
    keys = list(partition.items())
    dirs = [f"{k}={v}" for k, v in keys[:-1]]
    last_k, last_v = keys[-1]
    return data_dir() / root / dataset / Path(*dirs) / f"{last_k}={last_v}.parquet"


def partition_path(dataset: str, partition: dict[str, str]) -> Path:
    return _partition_path("raw", dataset, partition)


def partition_exists(dataset: str, partition: dict[str, str]) -> bool:
    return partition_path(dataset, partition).exists()


def _atomic_write(df: pl.DataFrame, path: Path) -> None:
    """임시 파일(pid·스레드별 고유 이름)에 쓴 뒤 교체. 여러 프로세스·스레드가 같은 파티션을 써도 바이트가 섞이지 않는다."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    df.write_parquet(tmp, compression="zstd")
    os.replace(tmp, path)


def write_partition(df: pl.DataFrame, dataset: str, partition: dict[str, str]) -> Path:
    path = partition_path(dataset, partition)
    _atomic_write(df, path)
    return path


# 임시(보충) 파티션 표시: daily 폴더·REST 로 만든 월 파티션은 공식 monthly 파일이 나오면 덮어써야 한다
def _partial_marker(dataset: str, partition: dict[str, str]) -> Path:
    p = partition_path(dataset, partition)
    return p.with_name(p.name + ".partial")


def mark_partial(dataset: str, partition: dict[str, str]) -> None:
    m = _partial_marker(dataset, partition)
    m.parent.mkdir(parents=True, exist_ok=True)
    m.touch()


def clear_partial(dataset: str, partition: dict[str, str]) -> None:
    with contextlib.suppress(FileNotFoundError):
        _partial_marker(dataset, partition).unlink()


def is_partial(dataset: str, partition: dict[str, str]) -> bool:
    return _partial_marker(dataset, partition).exists()


# ---------------------------------------------------------------- meta 로그 (append)
_meta_lock = threading.Lock()
_meta_buf: dict[str, list[dict]] = {}


def _meta_path(name: str) -> Path:
    # 프로세스별 파일 → REST·CoinGecko·백필이 동시에 돌아도 같은 파일을 안 건드린다. 읽을 때는 **/*.parquet
    return data_dir() / "meta" / name / f"date={today_utc()}" / f"proc={os.getpid()}.parquet"


def _write_meta(name: str, rows: list[dict]) -> None:
    path = _meta_path(name)
    new = pl.DataFrame(rows)
    if path.exists():
        new = pl.concat([pl.read_parquet(path), new], how="diagonal_relaxed")
    _atomic_write(new, path)


def flush_meta() -> None:
    """버퍼에 모인 로그를 파일로 내보낸다. 200행마다, 종료 시(atexit), 그리고 호출 시."""
    with _meta_lock:
        for name, rows in list(_meta_buf.items()):
            if rows:
                _write_meta(name, rows)
                _meta_buf[name] = []


atexit.register(flush_meta)


def _append(name: str, row: dict, immediate: bool = False) -> None:
    with _meta_lock:
        buf = _meta_buf.setdefault(name, [])
        buf.append(row)
        if not immediate and len(buf) < META_FLUSH_ROWS:
            return
        rows, _meta_buf[name] = buf, []
        _write_meta(name, rows)


def log_run(dataset: str, key: str, rows: int, status: str, seconds: float, note: str = "") -> None:
    _append("collector_runs", {
        "ts": now_ms(), "dataset": dataset, "key": key, "rows": int(rows),
        "status": status, "seconds": float(seconds), "note": note,
    })


def log_gap(dataset: str, symbol: str, start_ts: int, end_ts: int, reason: str) -> None:
    """reason ∈ {disconnected, unsubscribed, archive_missing}. 결측 기록은 즉시 쓴다."""
    _append("gaps", {
        "ts": now_ms(), "dataset": dataset, "symbol": symbol,
        "start_ts": int(start_ts), "end_ts": int(end_ts), "reason": reason,
    }, immediate=True)


# ---------------------------------------------------------------- 프로세스 간 락
@contextlib.contextmanager
def exclusive_lock(name: str):
    """data_dir/.{name}.lock 에 OS 파일 락(msvcrt)을 건다. 잡으면 True, 이미 누가 잡고 있으면 False 를 yield.
    프로세스가 어떻게 죽어도(Ctrl+C·로그오프·강제종료) OS 가 락을 풀어 주므로 stale 판단이 필요 없다.
    파일 자체는 남겨 둔다(존재 여부는 의미 없음, 내용 = 마지막 소유자 pid)."""
    import msvcrt  # ponytail: Windows PC 전용. 리눅스 서버로 가면 fcntl.flock(fd, LOCK_EX | LOCK_NB) 로 교체

    path = data_dir() / f".{name}.lock"
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_CREAT | os.O_RDWR)
    try:
        try:
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        except OSError:
            yield False
            return
        os.write(fd, str(os.getpid()).encode())
        try:
            yield True
        finally:
            os.lseek(fd, 0, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
    finally:
        os.close(fd)


# ---------------------------------------------------------------- 알림
def telegram(text: str) -> None:
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        print(f"[telegram] {text}")
        return
    try:
        requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                      json={"chat_id": chat, "text": text}, timeout=10)
    except requests.RequestException as e:  # 알림 실패가 수집을 멈추면 안 된다
        print(f"[telegram failed] {e}: {text}")
