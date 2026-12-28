"""호가 집행 백테스트용 과거 L1 데이터 — 바이낸스 아카이브 bookTicker(최우선 호가 틱) + aggTrades(체결 틱).
하루치 zip 을 받아 3시간마다 15분 창(00:00, 03:00, ..., 21:00 UTC 시작)만 잘라 저장하고 zip 은 버린다(메모리에서만 처리).
→ D:/crypto-data/raw/ob_windows/{book,trades}/{SYM}/{YYYY-MM-DD}.parquet
종목: 2023-09·2024-03 에 시장중립 북이 자주 보유한 롱 10·숏 10(BTC·ETH 제외).
실행: python -m research.ob_fetch  (이미 받은 날은 건너뜀)"""
from __future__ import annotations

import io
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

import polars as pl
import requests

from collectors.common import data_dir

LONG = ["BNBUSDT", "DOTUSDT", "ARBUSDT", "ADAUSDT", "LINKUSDT", "AVAXUSDT", "MATICUSDT", "APTUSDT", "UNIUSDT", "DYDXUSDT"]
SHORT = ["1000PEPEUSDT", "LPTUSDT", "WLDUSDT", "API3USDT", "WIFUSDT", "BAKEUSDT", "TOMOUSDT", "1000BONKUSDT", "LEVERUSDT", "CKBUSDT"]
MONTHS = [(date(2023, 9, 1), date(2023, 9, 30)), (date(2024, 3, 1), date(2024, 3, 30))]
WIN_H, WIN_MIN = range(0, 24, 3), 15
URL = "https://data.binance.vision/data/futures/um/daily/{k}/{s}/{s}-{k}-{d}.zip"
OUT = data_dir() / "raw/ob_windows"


def in_windows(ts: pl.Expr) -> pl.Expr:
    t = ts.cast(pl.Datetime("ms"))
    return t.dt.hour().is_in(list(WIN_H)) & (t.dt.minute() < WIN_MIN)


def fetch(kind: str, sym: str, d: date) -> pl.DataFrame | None:
    r = requests.get(URL.format(k=kind, s=sym, d=d.isoformat()), timeout=120)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        raw = z.read(z.namelist()[0])
    if kind == "bookTicker":
        df = pl.read_csv(raw, columns=["best_bid_price", "best_bid_qty", "best_ask_price", "best_ask_qty", "transaction_time"])
        df = df.rename({"best_bid_price": "bp", "best_bid_qty": "bq", "best_ask_price": "ap", "best_ask_qty": "aq", "transaction_time": "ts"})
    else:
        df = pl.read_csv(raw, columns=["price", "quantity", "transact_time", "is_buyer_maker"])
        df = df.rename({"price": "px", "quantity": "qty", "transact_time": "ts", "is_buyer_maker": "bm"})
    return df.filter(in_windows(pl.col("ts"))).sort("ts")


def job(sym: str, d: date) -> str:
    outs = {k: OUT / k / sym / f"{d}.parquet" for k in ("book", "trades")}
    if all(p.exists() for p in outs.values()):
        return f"skip {sym} {d}"
    try:
        for k, kind in (("book", "bookTicker"), ("trades", "aggTrades")):
            df = fetch(kind, sym, d)
            if df is None:
                return f"404 {sym} {d} {kind}"
            outs[k].parent.mkdir(parents=True, exist_ok=True)
            df.write_parquet(outs[k])
        return f"ok {sym} {d}"
    except Exception as e:  # noqa: BLE001
        return f"ERR {sym} {d} {e!r}"


def main() -> None:
    days = [a + timedelta(i) for a, b in MONTHS for i in range((b - a).days + 1)]
    jobs = [(s, d) for s in LONG + SHORT for d in days]
    with ThreadPoolExecutor(6) as ex:
        for i, msg in enumerate(ex.map(lambda j: job(*j), jobs), 1):
            if not msg.startswith(("ok", "skip")) or i % 50 == 0:
                print(f"[{i}/{len(jobs)}] {msg}", flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()
