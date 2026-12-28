"""남은 백필을 순서대로 끝까지 돌리는 재개 가능한 큐. 언제 끊겨도 다시 실행하면 안 받은 것만 이어서 받는다.

python scripts/backfill_queue.py            # 전체
python scripts/backfill_queue.py --no-1m    # 1분봉 제외

작업 스케줄러 'CryptoBackfill' 로 등록되어 있어 세션·터미널과 무관하게 돈다(python 직접 실행, cmd 리다이렉트 없음).
진행·자식 출력 로그: logs/backfill_queue.log
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))  # collectors 임포트용 (스크립트 직접 실행·테스트 양쪽)
PY = ROOT / ".venv/Scripts/python.exe"
LOG = ROOT / "logs/backfill_queue.log"

# (설명, 인자) 순서 = 중요도 순. 1분봉과 틱은 용량이 커서 마지막.
STEPS: list[tuple[str, list[str]]] = [
    ("um_funding", ["-m", "collectors.backfill", "--dataset", "um_funding", "--workers", "8"]),  # 11/17 19:08 --force 재수집 완료
    ("um_metrics", ["-m", "collectors.backfill", "--dataset", "um_metrics", "--workers", "8"]),
    # 11/17 23:40 이전에 받은 metrics 는 옛 파서(중복 행·OI=0 그대로) → 소급 정리. 멱등이라 매번 돌아도 됨
    ("um_metrics 소급 정리(중복·OI=0)", ["scripts/clean_metrics.py"]),
    ("um_markprice_1h", ["-m", "collectors.backfill", "--dataset", "um_markprice_1h", "--workers", "8"]),
    ("um_indexprice_1h", ["-m", "collectors.backfill", "--dataset", "um_indexprice_1h", "--workers", "8"]),
    ("spot_klines_1d", ["-m", "collectors.backfill", "--dataset", "spot_klines_1d", "--workers", "8"]),
    # 11/18 bookDepth: 원본(25초×10단계) 80GB 에서 디스크 위험으로 중단 → 시간 집계로 변환해 둠(44% 종목). 사용자 결정 "호가는 하지 말자,
    # 총 30~40GB 만" → 나머지 수집 안 함. 다시 받으려면: ("um_bookdepth", [..., "--dataset", "um_bookdepth", "--usdt-only", "--workers", "8"])
    ("coingecko 시총(365일, 무키 API 상한)", ["-m", "collectors.coingecko", "365"]),
    ("universe 재생성", ["-m", "collectors.universe"]),
    ("daily panel", ["-m", "collectors.panel", "--daily"]),
    # 1분봉은 전 종목(1,080, 25~35GB)이 아니라 월별 상위 50 에 들었던 종목만(441개, 약 12GB). {universe} 는 실행 시 치환
    ("um_klines_1m(상위 50 경험 종목)", ["-m", "collectors.backfill", "--dataset", "um_klines_1m", "--symbols", "{universe}", "--workers", "8"]),
    ("BTC·ETH aggTrades 2023~ → 1초 집계(다운로드 46GB)",
     ["-m", "collectors.backfill", "--dataset", "um_aggtrades", "--symbols", "BTCUSDT,ETHUSDT", "--since", "2023-01", "--workers", "4"]),
]
MIN_FREE_GB = 20  # 이보다 적으면 큰 단계는 건너뛰고 알린다


def universe_symbols() -> str:
    """meta/universe_monthly.parquet 에서 한 번이라도 상위 50 이었던 종목을 ',' 로 이어 돌려준다(--symbols 인자)."""
    import polars as pl
    from collectors.common import data_dir

    u = pl.read_parquet(data_dir() / "meta/universe_monthly.parquet")
    return ",".join(sorted(u.filter(pl.col("in_top50"))["symbol"].unique().to_list()))


def log(msg: str) -> None:
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-1m", action="store_true")
    a = ap.parse_args()
    LOG.parent.mkdir(exist_ok=True)
    from collectors.common import data_dir, telegram

    log("=== backfill queue start ===")
    for name, args in STEPS:
        if a.no_1m and "um_klines_1m" in args:
            continue
        free = shutil.disk_usage(data_dir()).free / 1e9
        if free < MIN_FREE_GB and ("1m" in name or "aggTrades" in name):
            log(f"skip {name}: disk free {free:.0f}GB < {MIN_FREE_GB}GB")
            continue
        log(f"--- {name}")
        t0 = time.time()
        args = [universe_symbols() if a == "{universe}" else a for a in args]
        # 자식 출력은 파이썬이 연 핸들로 같은 로그에 붙인다. cmd 의 >> 리다이렉트는 공유 모드가 없어서
        # 큐가 죽고 자식(coingecko 등)만 살아 있으면 다음 실행이 로그를 못 열어 exit=1 로 끝났다(11/17 22:09)
        with LOG.open("ab") as out:
            r = subprocess.run([str(PY), *args], cwd=ROOT, stdout=out, stderr=subprocess.STDOUT,
                               env={**__import__('os').environ, "PYTHONIOENCODING": "utf-8"})
        log(f"    exit={r.returncode} {(time.time() - t0) / 60:.1f}min, disk free {shutil.disk_usage(data_dir()).free / 1e9:.0f}GB")
        if r.returncode not in (0,) and "lock" not in name:
            telegram(f"backfill queue: {name} exit={r.returncode} (재실행하면 이어서 받음)")
    log("=== backfill queue done ===")
    telegram("backfill queue done")


if __name__ == "__main__":
    main()
