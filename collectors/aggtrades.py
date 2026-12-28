"""BTC·ETH 체결 틱 → 1초 집계. 틱 원본은 최근 90일만 보관(롤링).

틱 원본을 전 기간 두면 BTC 만 100GB 가 넘는다. 1초 집계는 하루 86,400행 이하라 연 1GB 미만.
체결이 없는 초는 행이 없다(0 채우기 금지).
"""
from __future__ import annotations

from datetime import date, timedelta

import polars as pl

from collectors import archive
from collectors.common import data_dir, log_run, write_partition

RAW_KEEP_DAYS = 90


def to_1s(df: pl.DataFrame) -> pl.DataFrame:
    taker_buy = ~pl.col("is_buyer_maker")  # 매수자가 메이커가 아니면 테이커 매수
    return (df.sort("ts")
            .with_columns((pl.col("ts") - pl.col("ts") % 1000).alias("sec"))
            .group_by("sec", maintain_order=True)
            .agg(open=pl.col("price").first(), high=pl.col("price").max(), low=pl.col("price").min(),
                 close=pl.col("price").last(), volume=pl.col("qty").sum(),
                 quote_volume=(pl.col("price") * pl.col("qty")).sum(),
                 taker_buy_volume=pl.col("qty").filter(taker_buy).sum(),
                 taker_sell_volume=pl.col("qty").filter(~taker_buy).sum(),
                 trades=pl.len().cast(pl.Int32))
            .rename({"sec": "ts"}))


def _key(symbol: str, day: str) -> str:
    return f"data/futures/um/daily/aggTrades/{symbol}/{symbol}-aggTrades-{day}.zip"


def process(symbol: str, day: str) -> int:
    """하루치 다운로드 → 1초 집계 저장. 최근 RAW_KEEP_DAYS 안이면 틱 원본도 저장."""
    raw = archive.parse("um_aggtrades", archive.download(_key(symbol, day)))
    sec = to_1s(raw)
    write_partition(sec, "um_aggtrades_1s", {"symbol": symbol, "date": day})
    if date.fromisoformat(day) >= date.today() - timedelta(days=RAW_KEEP_DAYS):
        write_partition(raw, "um_aggtrades_raw", {"symbol": symbol, "date": day})
    return sec.height


def prune_raw(keep_days: int = RAW_KEEP_DAYS) -> int:
    cutoff = (date.today() - timedelta(days=keep_days)).isoformat()
    root = data_dir() / "raw/um_aggtrades_raw"
    n = 0
    if not root.exists():
        return 0
    for p in root.rglob("date=*.parquet"):
        if p.stem.split("=", 1)[1] < cutoff:
            p.unlink()
            n += 1
    return n
