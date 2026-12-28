"""monthly 아카이브가 아직 안 나온 '이번 달' 데이터를 daily 폴더와 REST 로 보충해 월 파티션에 합친다.

monthly 파일은 달이 끝난 뒤 며칠 후에 올라온다. 그 사이 패널이 지난달에서 끊기지 않게
daily 폴더(클라인·마크·지수·현물)와 REST(펀딩)로 최근 N일을 받아 같은 월 파티션에 ts 기준으로 merge 한다.
"""
from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone

import polars as pl
import requests

from collectors import archive
from collectors.common import log_run, mark_partial, partition_path, write_partition

MONTHLY_KLINE_DATASETS = ["um_klines_1d", "um_klines_1h", "um_markprice_1h", "um_indexprice_1h",
                          "spot_klines_1d"]  # spot 1h 는 11/18 삭제


def merge_into_month(dataset: str, partition: dict[str, str], new: pl.DataFrame) -> int:
    path = partition_path(dataset, partition)
    if path.exists():
        new = pl.concat([pl.read_parquet(path), new], how="diagonal_relaxed")
    new = new.unique("ts", keep="last").sort("ts")
    write_partition(new, dataset, partition)
    mark_partial(dataset, partition)  # 공식 monthly 파일이 나오면 backfill 이 덮어쓴다
    return new.height


def _days_present(dataset: str, symbol: str, days: list[str]) -> set[str]:
    """해당 월 파티션에 이미 있는 날짜들(UTC)."""
    out: set[str] = set()
    for ym in {d[:7] for d in days}:
        path = partition_path(dataset, {"symbol": symbol, "year": ym[:4], "month": ym[5:7]})
        if path.exists():
            ts = pl.read_parquet(path, columns=["ts"])["ts"]
            out |= set(pl.from_epoch(ts, time_unit="ms").dt.strftime("%Y-%m-%d").unique().to_list())
    return out


def _daily_key(dataset: str, symbol: str, day: str) -> str:
    ds = archive.DATASETS[dataset]
    base = f"data/{archive.MARKET_PATH[ds['market']]}/daily/{ds['kind']}/{symbol}/"
    if ds["interval"]:
        return f"{base}{ds['interval']}/{symbol}-{ds['interval']}-{day}.zip"
    return f"{base}{symbol}-{ds['kind']}-{day}.zip"


def supplement_klines(dataset: str, symbols: list[str], days: list[str], workers: int = 8) -> int:
    """daily 폴더 파일을 받아 (symbol, year, month) 파티션에 merge. 받은 파일 수를 돌려준다."""
    def one(symbol: str) -> int:
        got = 0
        frames: dict[tuple, list[pl.DataFrame]] = {}
        present = _days_present(dataset, symbol, days)
        refresh = set(days[-2:])  # 마지막 2일은 아카이브가 늦게 갱신될 수 있어 항상 다시 받는다
        for d in days:
            if d in present and d not in refresh:
                continue
            try:
                df = archive.parse(dataset, archive.download(_daily_key(dataset, symbol, d)))
            except FileNotFoundError:
                continue
            y, m = d[:4], d[5:7]
            frames.setdefault((y, m), []).append(df)
            got += 1
        for (y, m), fs in frames.items():
            merge_into_month(dataset, {"symbol": symbol, "year": y, "month": m}, pl.concat(fs))
        return got

    with ThreadPoolExecutor(max_workers=workers) as ex:
        return sum(ex.map(one, symbols))


def supplement_funding(symbols: list[str], limit: int = 1000) -> int:
    """REST /fapi/v1/fundingRate 최근 N건을 월 파티션에 merge (fundingRate 는 daily 아카이브가 없다)."""
    n = 0
    for s in symbols:
        try:
            r = requests.get("https://fapi.binance.com/fapi/v1/fundingRate",
                             params={"symbol": s, "limit": limit}, timeout=30)
            r.raise_for_status()
            rows = r.json()
        except requests.RequestException as e:
            log_run("um_funding_recent", s, 0, "error", 0, repr(e)[:200])
            continue
        if not rows:
            continue
        df = pl.DataFrame({"ts": [int(x["fundingTime"]) for x in rows],
                           "interval_hours": [8] * len(rows),
                           "funding_rate": [float(x["fundingRate"]) for x in rows]},
                          schema={"ts": pl.Int64, "interval_hours": pl.Int16, "funding_rate": pl.Float64})
        # 정산 시각은 00:00:00.xxx 처럼 ms 가 붙어 올 수 있어 시 단위로 내린다 (아카이브와 동일 키)
        df = df.with_columns((pl.col("ts") - pl.col("ts") % 3_600_000).alias("ts"))
        df = df.with_columns(pl.from_epoch("ts", time_unit="ms").dt.strftime("%Y|%m").alias("ym"))
        for (ym,), g in df.group_by(["ym"]):
            y, m = ym.split("|")
            merge_into_month("um_funding", {"symbol": s, "year": y, "month": m}, g.drop("ym"))
        n += 1
        time.sleep(0.2)
    return n


def month_to_date_days(today: date | None = None) -> list[str]:
    """이번 달 1일 ~ 어제(UTC). monthly 파일이 아직 없는 구간 전체를 매일 다시 받아 구멍을 남기지 않는다."""
    today = today or datetime.now(timezone.utc).date()
    first = today.replace(day=1)
    return [(first + timedelta(days=i)).isoformat() for i in range((today - first).days)]


def run_all(active_symbols: list[str], spot_symbols: list[str]) -> dict:
    t0 = time.time()
    out = {}
    d = month_to_date_days()
    if not d:  # 매월 1일: 어제는 지난달 → monthly 파일이 맡는다
        out["um_funding"] = supplement_funding(active_symbols)
        return out
    for ds in MONTHLY_KLINE_DATASETS:
        syms = spot_symbols if ds.startswith("spot") else active_symbols
        out[ds] = supplement_klines(ds, syms, d)
    out["um_funding"] = supplement_funding(active_symbols)
    log_run("recent", ",".join(d), sum(out.values()), "ok", time.time() - t0)
    return out
