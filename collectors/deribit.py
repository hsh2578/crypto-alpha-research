"""Deribit 내재변동성 지수 DVOL 일봉 (BTC·ETH, 2021-03~, 공개 API 키 불필요).
변동성 레짐 필터·변동성 위험 프리미엄(IV−RV) 전략용. → raw/deribit_dvol_1d/symbol=BTC.parquet
전체를 매번 다시 받아 덮어쓴다(요청 2~3번) — 멱등.

python -m collectors.deribit
"""
from __future__ import annotations

import time

import polars as pl
import requests

from collectors.common import now_ms, write_partition

DATASET = "deribit_dvol_1d"
URL = "https://www.deribit.com/api/v2/public/get_volatility_index_data"
COLS = ["ts", "open", "high", "low", "close"]


def dvol_frame(result: dict) -> pl.DataFrame:
    data = result.get("data") or []
    if not data:
        return pl.DataFrame(schema={"ts": pl.Int64, **{c: pl.Float64 for c in COLS[1:]}})
    return (pl.DataFrame(data, schema=COLS, orient="row")
            .with_columns(pl.col("ts").cast(pl.Int64), *[pl.col(c).cast(pl.Float64) for c in COLS[1:]])
            .sort("ts"))


def fetch(currency: str) -> pl.DataFrame:
    frames, end = [], now_ms()
    while True:  # 최신부터 1,000행씩 뒤로 (continuation = 다음 end)
        r = requests.get(URL, params={"currency": currency, "start_timestamp": 0, "end_timestamp": end,
                                      "resolution": "1D"}, timeout=30)
        r.raise_for_status()
        res = r.json()["result"]
        df = dvol_frame(res)
        if df.is_empty():
            break
        frames.append(df)
        if not res.get("continuation"):
            break
        end = res["continuation"]
        time.sleep(0.3)
    return pl.concat(frames).unique("ts").sort("ts") if frames else dvol_frame({})


def run() -> dict:
    out = {}
    for cur in ("BTC", "ETH"):
        df = fetch(cur)
        write_partition(df, DATASET, {"symbol": cur})
        out[cur] = df.height
    return out


if __name__ == "__main__":
    print(run())
