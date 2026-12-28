"""CoinGecko 무료 API 로 일별 시가총액 수집 (키 불필요, 분당 25회 이하).

바이낸스에는 유통공급량이 없어 log_mcap·turnover 팩터에 필요하다.
매핑: 시총 상위 2,000 코인의 symbol 과 선물 base 를 대문자로 맞춘다. 1000PEPE 처럼 접두 배수는 떼고 multiplier 에 기록.
"""
from __future__ import annotations

import os
import re
import time
from pathlib import Path

import polars as pl
import requests

from collectors.common import data_dir, log_run, write_partition

API = "https://api.coingecko.com/api/v3"
SLEEP = 2.5  # 분당 24회
PREFIX = re.compile(r"^(1000000|1000)(?=[A-Z])")


def _get(path: str, params: dict | None = None) -> dict | list:
    for attempt in range(4):
        r = requests.get(f"{API}{path}", params=params, timeout=30)
        if r.status_code == 429:
            time.sleep(60 * (attempt + 1))
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError(f"coingecko rate limited: {path}")


def _split_base(base: str) -> tuple[str, int]:
    m = PREFIX.match(base)
    if m:
        return base[m.end():], int(m.group(1))
    return base, 1


def build_mapping_from(markets: list[dict], bases: list[str]) -> pl.DataFrame:
    best: dict[str, dict] = {}
    for c in markets:
        sym = (c.get("symbol") or "").upper()
        if sym and (sym not in best or (c.get("market_cap") or 0) > (best[sym].get("market_cap") or 0)):
            best[sym] = c
    rows = []
    for b in bases:
        core, mult = _split_base(b)
        hit = best.get(core)
        rows.append({"base": b, "coingecko_id": hit["id"] if hit else None, "multiplier": mult,
                     "method": "symbol" if hit else None})
    return pl.DataFrame(rows, schema={"base": pl.Utf8, "coingecko_id": pl.Utf8,
                                      "multiplier": pl.Int64, "method": pl.Utf8})


def fetch_markets(pages: int = 8) -> list[dict]:
    out: list[dict] = []
    for p in range(1, pages + 1):
        out += _get("/coins/markets", {"vs_currency": "usd", "per_page": 250, "page": p,
                                       "order": "market_cap_desc"})
        time.sleep(SLEEP)
    return out


def build_mapping() -> pl.DataFrame:
    sym = pl.read_parquet(data_dir() / "meta/symbols.parquet")
    bases = sorted(set(sym["base"].to_list()))
    m = build_mapping_from(fetch_markets(), bases)
    m = sym.select("symbol", "base").join(m, on="base", how="left")
    p = data_dir() / "meta/coingecko_map.parquet"
    tmp = p.with_suffix(".parquet.tmp")
    m.write_parquet(tmp, compression="zstd")
    os.replace(tmp, p)
    return m


def backfill_mcap(coingecko_id: str, days: str = "365") -> pl.DataFrame:
    # 공개(무키) API 는 과거 365일까지만. days=max 는 401 (11/17 실측). 더 과거 시총은 close×유통량 proxy 로
    j = _get(f"/coins/{coingecko_id}/market_chart", {"vs_currency": "usd", "days": days, "interval": "daily"})
    df = pl.DataFrame({
        "ts": [int(x[0]) for x in j["market_caps"]],
        "mcap_usd": [float(x[1]) if x[1] is not None else None for x in j["market_caps"]],
        "volume_usd": [float(x[1]) if x[1] is not None else None for x in j["total_volumes"]],
        "price_usd": [float(x[1]) if x[1] is not None else None for x in j["prices"]],
    }, schema={"ts": pl.Int64, "mcap_usd": pl.Float64, "volume_usd": pl.Float64, "price_usd": pl.Float64})
    # 자정 정각이 아닌 마지막 행은 '지금' 값 → 제거
    return df.filter(pl.col("ts") % 86_400_000 == 0)


def _merge_write(symbol: str, df: pl.DataFrame) -> None:
    df = df.with_columns(pl.from_epoch("ts", time_unit="ms").dt.strftime("%Y").alias("year"))
    for (y,), g in df.group_by(["year"]):
        part = {"symbol": symbol, "year": y}
        path = data_dir() / "raw/cg_mcap" / f"symbol={symbol}" / f"year={y}.parquet"
        g = g.drop("year")
        if path.exists():
            g = pl.concat([pl.read_parquet(path), g]).unique("ts", keep="last").sort("ts")
        write_partition(g, "cg_mcap", part)


def daily(days: str = "7") -> dict:
    """매핑된 전 종목의 최근 N일 시총을 받아 연 파티션에 merge. 초기 1회는 days='365'(무키 API 상한)."""
    t0 = time.time()
    m = pl.read_parquet(data_dir() / "meta/coingecko_map.parquet").filter(pl.col("coingecko_id").is_not_null())
    ids = m.group_by("coingecko_id").agg(pl.col("symbol"))
    ok = failed = 0
    for i, r in enumerate(ids.iter_rows(named=True), 1):
        try:
            df = backfill_mcap(r["coingecko_id"], days)
            for s in r["symbol"]:
                _merge_write(s, df)
            ok += 1
        except Exception as e:  # noqa: BLE001
            failed += 1
            log_run("cg_mcap", r["coingecko_id"], 0, "error", 0, repr(e)[:200])
        time.sleep(SLEEP)
        if i % 50 == 0:
            print(f"  coingecko {i}/{ids.height}", flush=True)
    log_run("cg_mcap", f"days={days}", ok, "ok" if not failed else "partial", time.time() - t0)
    return {"ids": ids.height, "ok": ok, "failed": failed, "seconds": round(time.time() - t0)}


if __name__ == "__main__":
    import sys
    m = build_mapping()
    print(f"mapped {m['coingecko_id'].is_not_null().sum()}/{m.height} symbols", flush=True)
    print(daily(days=sys.argv[1] if len(sys.argv) > 1 else "365"), flush=True)
