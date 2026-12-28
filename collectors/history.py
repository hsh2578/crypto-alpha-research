"""BTC·ETH 장기 일봉 (바이낸스 이전, 키 불필요). 시계열 전략(추세추종 등)의 10년 검증용.

- BTCUSD: Bitstamp 2011-08-18~  → raw/ext_klines_1d/symbol=BTCUSD/source=bitstamp.parquet
- ETHUSD: Coinbase 2016-05-18~  → raw/ext_klines_1d/symbol=ETHUSD/source=coinbase.parquet
전체를 매번 다시 받아 덮어쓴다(BTC 15년 ≈ 5,500행, 요청 6번) — 멱등, daily_job 에서 매일 호출해도 된다.

python -m collectors.history
"""
from __future__ import annotations

import time
from datetime import datetime, timezone

import polars as pl
import requests

from collectors.common import write_partition

DATASET = "ext_klines_1d"
COLS = ["ts", "open", "high", "low", "close", "volume"]
DAY_S = 86_400


def bitstamp_frame(j: dict) -> pl.DataFrame:
    rows = j["data"]["ohlc"]
    if not rows:
        return pl.DataFrame(schema={"ts": pl.Int64, **{c: pl.Float64 for c in COLS[1:]}})
    return (pl.DataFrame(rows)
            .select((pl.col("timestamp").cast(pl.Int64) * 1000).alias("ts"),
                    *[pl.col(c).cast(pl.Float64) for c in COLS[1:]])
            .sort("ts"))


def coinbase_frame(raw: list[list]) -> pl.DataFrame:
    # [time, low, high, open, close, volume]
    return (pl.DataFrame(raw, schema=["t", "low", "high", "open", "close", "volume"], orient="row")
            .select((pl.col("t").cast(pl.Int64) * 1000).alias("ts"),
                    *[pl.col(c).cast(pl.Float64) for c in COLS[1:]])
            .sort("ts"))


def fetch_bitstamp(pair: str = "btcusd", start_s: int = 1_313_625_600) -> pl.DataFrame:
    frames, now = [], int(time.time())
    while start_s < now:
        r = requests.get(f"https://www.bitstamp.net/api/v2/ohlc/{pair}/",
                         params={"step": DAY_S, "limit": 1000, "start": start_s}, timeout=30)
        r.raise_for_status()
        df = bitstamp_frame(r.json())
        if df.is_empty():
            break
        frames.append(df)
        start_s = df["ts"][-1] // 1000 + DAY_S
        time.sleep(0.5)
    return pl.concat(frames).unique("ts").sort("ts")


def fetch_coinbase(product: str = "ETH-USD", start_s: int = 1_463_529_600) -> pl.DataFrame:
    frames, now = [], int(time.time())
    while start_s < now:
        end_s = start_s + 299 * DAY_S
        iso = lambda s: datetime.fromtimestamp(s, timezone.utc).isoformat()  # noqa: E731
        r = requests.get(f"https://api.exchange.coinbase.com/products/{product}/candles",
                         params={"granularity": DAY_S, "start": iso(start_s), "end": iso(end_s)}, timeout=30)
        r.raise_for_status()
        if r.json():
            frames.append(coinbase_frame(r.json()))
        start_s = end_s + DAY_S
        time.sleep(0.4)  # 공개 한도 10 req/s
    return pl.concat(frames).unique("ts").sort("ts")


def run() -> dict:
    out = {}
    for symbol, source, fn in (("BTCUSD", "bitstamp", fetch_bitstamp), ("ETHUSD", "coinbase", fetch_coinbase)):
        df = fn()
        write_partition(df, DATASET, {"symbol": symbol, "source": source})
        out[symbol] = (df.height, datetime.fromtimestamp(df["ts"][0] / 1000, timezone.utc).date().isoformat())
    return out


if __name__ == "__main__":
    print(run())
