"""아카이브 백필 CLI.

python -m collectors.backfill --dataset um_klines_1d [--symbols BTCUSDT,ETHUSDT] [--since 2023-01] [--workers 6]

- 이미 있는 파티션은 건너뛴다(덮어쓰기 없음 → 중복 없음).
- 404 는 meta/gaps 에 archive_missing 으로 남긴다.
- um_aggtrades 는 --symbols 필수(전 종목은 용량 과다).
"""
from __future__ import annotations

import argparse
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from collectors import aggtrades, archive
from collectors.common import clear_partial, exclusive_lock, is_partial, log_gap, log_run, partition_exists, write_partition

# 받은 그대로 저장하지 않는 데이터셋: 존재 여부는 가공 결과 파티션으로 판단
STORED_AS = {"um_aggtrades": "um_aggtrades_1s"}


def _date_key(partition: dict[str, str]) -> str:
    return partition.get("date") or f"{partition['year']}-{partition['month']}"


def _all_keys(dataset: str, symbols: list[str], workers: int = 8) -> list[str]:
    """종목별 S3 목록 조회를 병렬로. 1,000개 넘는 종목을 순차로 돌면 다운로드 전에 10분이 간다."""
    ds = archive.DATASETS[dataset]
    with ThreadPoolExecutor(max_workers=workers) as ex:
        lists = ex.map(lambda s: archive.list_files(ds["market"], ds["kind"], ds["freq"], s, ds["interval"]), symbols)
    return [k for ks in lists for k in ks]


def plan(dataset: str, symbols: list[str] | None, since: str | None,
         all_keys: list[str] | None = None, force: bool = False) -> list[str]:
    """받을 키 목록. 이미 있는 파티션은 건너뛰되, 보충(.partial) 파티션은 공식 파일로 덮어쓰기 위해 포함한다."""
    ds = archive.DATASETS[dataset]
    if symbols is None:
        symbols = archive.list_symbols(ds["market"], ds["kind"], ds["freq"])
    if all_keys is None:
        all_keys = _all_keys(dataset, symbols)
    keys: list[str] = []
    for k in all_keys:
        try:
            part = archive.partition_for(dataset, k)
        except ValueError:  # 아카이브에 가끔 날짜 없는 이상 파일이 있음(…-metrics-1993.zip). 한 파일이 전체를 멈추면 안 된다
            print(f"[skip] unparsable key {k}", flush=True)
            continue
        if since and _date_key(part)[: len(since)] < since:
            continue
        stored = STORED_AS.get(dataset, dataset)
        if not force and partition_exists(stored, part) and not is_partial(stored, part):
            continue
        keys.append(k)
    return keys


def _one(dataset: str, key: str) -> str:
    part = archive.partition_for(dataset, key)
    t0 = time.time()
    try:
        if dataset == "um_aggtrades":
            rows = aggtrades.process(part["symbol"], part["date"])
        else:
            df = archive.parse(dataset, archive.download(key))
            write_partition(df, dataset, part)
            clear_partial(dataset, part)  # 공식 파일로 확정
            rows = df.height
        log_run(dataset, key.rsplit("/", 1)[-1], rows, "ok", time.time() - t0)
        return "ok"
    except FileNotFoundError:
        d = _date_key(part)
        log_gap(dataset, part["symbol"], 0, 0, "archive_missing")
        log_run(dataset, key.rsplit("/", 1)[-1], 0, "missing", time.time() - t0, d)
        return "failed"
    except Exception as e:  # noqa: BLE001 — 한 파일 실패가 전체를 멈추면 안 된다
        log_run(dataset, key.rsplit("/", 1)[-1], 0, "error", time.time() - t0, repr(e)[:200])
        return "failed"


def run(dataset: str, symbols: list[str] | None = None, since: str | None = None,
        workers: int = 6, force: bool = False, usdt_only: bool = False) -> dict:
    if dataset == "um_aggtrades" and not symbols:
        raise ValueError("um_aggtrades 는 --symbols 필수 (전 종목 금지)")
    ds = archive.DATASETS[dataset]
    if symbols is None:
        symbols = archive.list_symbols(ds["market"], ds["kind"], ds["freq"])
    if usdt_only:  # bookDepth 아카이브엔 USDC 페어 80개가 섞여 있음(11/18 삭제)
        symbols = [s for s in symbols if s.endswith("USDT")]
    all_keys = _all_keys(dataset, symbols)
    keys = plan(dataset, symbols, since, all_keys, force=force)
    result = {"ok": 0, "skipped": len(all_keys) - len(keys), "failed": 0}
    print(f"[{dataset}] {len(symbols)} symbols, {len(keys)} files to fetch, {result['skipped']} skipped", flush=True)
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(_one, dataset, k) for k in keys]
        for i, f in enumerate(as_completed(futs), 1):
            result[f.result()] += 1
            if i % 100 == 0 or i == len(keys):
                print(f"  {i}/{len(keys)} done, failed={result['failed']}, {time.time()-t0:.0f}s", flush=True)
    return result


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True, choices=sorted(archive.DATASETS))
    ap.add_argument("--symbols", help="쉼표 구분. 생략하면 아카이브 전 종목")
    ap.add_argument("--since", help="YYYY-MM 또는 YYYY-MM-DD. 그 이전 파일 제외")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--force", action="store_true", help="이미 있는 파티션도 다시 받아 덮어쓴다")
    ap.add_argument("--usdt-only", action="store_true", help="USDT 페어만 (bookDepth 아카이브엔 USDC 페어 80개가 섞여 있음)")
    a = ap.parse_args()
    syms = a.symbols.split(",") if a.symbols else None
    with exclusive_lock("backfill") as got:  # daily_job 의 아카이브 단계와 같은 파티션을 동시에 쓰지 않도록
        if not got:
            raise SystemExit("다른 백필/일일작업이 실행 중 (D:/crypto-data/.backfill.lock)")
        print(run(a.dataset, syms, a.since, a.workers, force=a.force, usdt_only=a.usdt_only), flush=True)


if __name__ == "__main__":
    main()
