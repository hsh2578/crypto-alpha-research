"""바이낸스 선물 REST 일일 보충 (키 불필요).

아카이브에 아직 안 올라온 최근 1~2일분과, 아카이브 metrics 에 없을 수 있는 global 계정 L/S 비율을 매일 받아 둔다.
OI·L/S 엔드포인트는 최근 30일만 준다 → 하루라도 빠지면 그 구간은 아카이브가 채울 때까지 비어 있다.
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Literal

import polars as pl
import requests

from collectors.common import data_dir, log_run, today_utc, write_partition

FAPI = "https://fapi.binance.com"
SLEEP = 0.3  # 호출 간격(초). 종목 659 × 4호출 ≈ 13분
LS_PATH = {"global_account": "globalLongShortAccountRatio",
           "top_account": "topLongShortAccountRatio",
           "top_position": "topLongShortPositionRatio"}


def _get(path: str, params: dict | None = None) -> list | dict:
    for attempt in range(4):
        r = requests.get(f"{FAPI}{path}", params=params, timeout=30)
        if r.status_code in (429, 418):
            time.sleep(60 * (attempt + 1))
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError(f"rate limited: {path}")


def fetch_exchange_info() -> dict:
    return _get("/fapi/v1/exchangeInfo")


def fetch_oi(symbol: str, period: str = "5m", limit: int = 500) -> pl.DataFrame:
    rows = _get("/futures/data/openInterestHist", {"symbol": symbol, "period": period, "limit": limit})
    return pl.DataFrame({
        "ts": [int(r["timestamp"]) for r in rows], "symbol": [symbol] * len(rows),
        "oi": [float(r["sumOpenInterest"]) for r in rows],
        "oi_value": [float(r["sumOpenInterestValue"]) for r in rows],
    }, schema={"ts": pl.Int64, "symbol": pl.Utf8, "oi": pl.Float64, "oi_value": pl.Float64})


def fetch_ls(symbol: str, kind: Literal["global_account", "top_account", "top_position"],
             period: str = "5m", limit: int = 500) -> pl.DataFrame:
    rows = _get(f"/futures/data/{LS_PATH[kind]}", {"symbol": symbol, "period": period, "limit": limit})
    return pl.DataFrame({
        "ts": [int(r["timestamp"]) for r in rows], "symbol": [symbol] * len(rows),
        "long_ratio": [float(r["longAccount"]) for r in rows],
        "short_ratio": [float(r["shortAccount"]) for r in rows],
        "ls_ratio": [float(r["longShortRatio"]) for r in rows],
    }, schema={"ts": pl.Int64, "symbol": pl.Utf8, "long_ratio": pl.Float64,
               "short_ratio": pl.Float64, "ls_ratio": pl.Float64})


def fetch_premium_index() -> pl.DataFrame:
    rows = _get("/fapi/v1/premiumIndex")
    return pl.DataFrame({
        "ts": [int(r["time"]) for r in rows], "symbol": [r["symbol"] for r in rows],
        "mark_price": [float(r["markPrice"]) for r in rows],
        "index_price": [float(r["indexPrice"]) for r in rows],
        "last_funding_rate": [float(r["lastFundingRate"] or 0) for r in rows],
        "next_funding_ts": [int(r["nextFundingTime"]) for r in rows],
    }, schema={"ts": pl.Int64, "symbol": pl.Utf8, "mark_price": pl.Float64, "index_price": pl.Float64,
               "last_funding_rate": pl.Float64, "next_funding_ts": pl.Int64})


def active_symbols() -> list[str]:
    info = fetch_exchange_info()
    return sorted(s["symbol"] for s in info["symbols"]
                  if s.get("status") == "TRADING" and s.get("quoteAsset") == "USDT"
                  and s.get("contractType") == "PERPETUAL")


def daily(date: str | None = None) -> dict:
    date = date or today_utc()
    t0 = time.time()
    info = fetch_exchange_info()
    p = data_dir() / "raw/rest_exchangeinfo" / f"date={date}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(info), encoding="utf-8")

    prem = fetch_premium_index()
    write_partition(prem, "rest_premium", {"date": date})

    symbols = active_symbols()
    failed = 0
    for i, s in enumerate(symbols, 1):
        try:
            write_partition(fetch_oi(s), "rest_oi", {"date": date, "symbol": s})
            time.sleep(SLEEP)
            for kind in LS_PATH:
                write_partition(fetch_ls(s, kind), f"rest_ls_{kind}", {"date": date, "symbol": s})
                time.sleep(SLEEP)
        except Exception as e:  # noqa: BLE001 — 한 종목 실패가 나머지를 막으면 안 된다
            failed += 1
            log_run("rest_daily", s, 0, "error", 0, repr(e)[:200])
        if i % 100 == 0:
            print(f"  rest {i}/{len(symbols)}", flush=True)
    log_run("rest_daily", date, len(symbols) - failed, "ok" if not failed else "partial", time.time() - t0)
    return {"symbols": len(symbols), "failed": failed, "seconds": round(time.time() - t0)}


if __name__ == "__main__":
    print(daily(), flush=True)
