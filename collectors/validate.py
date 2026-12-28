"""수집 직후 검증. 위반을 문자열 목록으로 돌려준다(예외를 던지지 않는다 — raw 는 어쨌든 저장).

검사: ts 단조증가·중복 없음 / 가격·수량·OI 음수 없음 / 캔들 간격 누락 목록.
"""
from __future__ import annotations

import polars as pl

from collectors.archive import DATASETS

INTERVAL_MS = {"1m": 60_000, "1h": 3_600_000, "1d": 86_400_000}
NON_NEGATIVE = {"open", "high", "low", "close", "volume", "quote_volume", "trades", "taker_buy_volume",
                "taker_buy_quote_volume", "oi", "oi_value", "depth", "notional", "qty", "price"}


def check(dataset: str, df: pl.DataFrame) -> list[str]:
    msgs: list[str] = []
    if df.height == 0:
        return ["empty"]
    if "ts" in df.columns:
        if not df["ts"].is_sorted():
            msgs.append("ts not monotonic")
        key = ["ts", "pct"] if dataset == "um_bookdepth" and "pct" in df.columns else ["ts"]
        dups = df.height - df.select(key).n_unique()
        if dups:
            msgs.append(f"duplicate {'+'.join(key)}: {dups}")
    for c in df.columns:
        if c in NON_NEGATIVE and df[c].dtype.is_numeric() and (df[c] < 0).any():
            msgs.append(f"negative {c}: {(df[c] < 0).sum()}")
    interval = INTERVAL_MS.get((DATASETS.get(dataset) or {}).get("interval") or "")
    if interval and "ts" in df.columns and df.height > 1:
        gaps = df["ts"].sort().diff().drop_nulls()
        missing = int(((gaps // interval) - 1).clip(lower_bound=0).sum())
        if missing:
            msgs.append(f"missing candles: {missing}")
    return msgs
