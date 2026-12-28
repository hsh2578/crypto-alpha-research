"""거래소 간 가격 괴리 계산용 — 각 거래소 USDT 무기한 1일봉(UTC 00:00 기준). 펀딩 파일이 있는 심볼만.
저장: D:/crypto-data/raw/xex_klines/{venue}/{SYMBOL}.parquet [date, high, low, close]
실행: python -m collectors.xex_klines"""
from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

import polars as pl
import requests

from collectors.xex_funding import RAW, RECENT_MS, _base, hl_coin

OUT = RAW.parent / "xex_klines"


def _rows(rows, ms=True):
    return [(datetime.fromtimestamp(int(r[0]) / (1000 if ms else 1), timezone.utc).date(), float(r[1]), float(r[2]), float(r[3])) for r in rows]


def bybit(sym):
    out, end = [], None
    while True:
        p = {"category": "linear", "symbol": sym, "interval": "D", "limit": 1000}
        if end:
            p["end"] = end
        rows = (requests.get("https://api.bybit.com/v5/market/kline", params=p, timeout=20).json().get("result") or {}).get("list") or []
        if not rows:
            return out
        out += _rows([(r[0], r[2], r[3], r[4]) for r in rows])
        if len(rows) < 1000:
            return out
        end = min(int(r[0]) for r in rows) - 1


def okx(sym):
    rows = requests.get("https://www.okx.com/api/v5/market/history-candles", timeout=20,
                        params={"instId": f"{_base(sym)}-USDT-SWAP", "bar": "1Dutc", "limit": 100}).json().get("data") or []
    return _rows([(r[0], r[2], r[3], r[4]) for r in rows])


def bitget(sym):
    for name in (f"{_base(sym)}USDT", sym):
        rows = requests.get("https://api.bitget.com/api/v2/mix/market/candles", timeout=20,
                            params={"symbol": name, "productType": "usdt-futures", "granularity": "1Dutc", "limit": 100}).json().get("data") or []
        if rows:
            return _rows([(r[0], r[2], r[3], r[4]) for r in rows])
    return []


def gate(sym):
    rows = requests.get("https://api.gateio.ws/api/v4/futures/usdt/candlesticks", timeout=20,
                        params={"contract": f"{_base(sym)}_USDT", "interval": "1d", "limit": 100}).json()
    return _rows([(r["t"], r["h"], r["l"], r["c"]) for r in rows], ms=False) if isinstance(rows, list) else []


def hyperliquid(sym):
    for _ in range(5):
        r = requests.post("https://api.hyperliquid.xyz/info", timeout=20, json={"type": "candleSnapshot", "req": {
            "coin": hl_coin(sym), "interval": "1d", "startTime": RECENT_MS - 10 * 86_400_000, "endTime": int(time.time() * 1000)}})
        if r.status_code != 429:
            break
        time.sleep(10)
    rows = r.json() if r.ok else []
    time.sleep(1)
    return _rows([(x["t"], x["h"], x["l"], x["c"]) for x in rows]) if isinstance(rows, list) else []


def run(venue):
    d = OUT / venue
    d.mkdir(parents=True, exist_ok=True)
    fetch = globals()[venue]
    syms = [f.stem for f in (RAW / venue).glob("*.parquet") if not (d / f.name).exists()]

    def one(s):
        try:
            rows = fetch(s)
        except Exception as e:
            print(venue, s, "error", e, flush=True)
            return
        if rows:
            (pl.DataFrame(rows, schema={"date": pl.Date, "high": pl.Float64, "low": pl.Float64, "close": pl.Float64}, orient="row")
               .unique("date").sort("date").write_parquet(d / f"{s}.parquet"))

    with ThreadPoolExecutor(1 if venue in ("hyperliquid", "okx") else 6) as ex:
        list(ex.map(one, syms))
    print(venue, len(syms), len(list(d.glob("*.parquet"))), flush=True)


if __name__ == "__main__":
    with ThreadPoolExecutor(5) as ex:
        list(ex.map(run, ["bybit", "okx", "bitget", "gate", "hyperliquid"]))
