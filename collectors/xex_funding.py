"""거래소 간 펀딩 차익 검증용 — 바이빗·하이퍼리퀴드 펀딩 이력(무료 공개 API, 키 불필요).
저장: D:/crypto-data/raw/xex_funding/{venue}/{SYMBOL}.parquet  [ts(ms), rate]  (바이낸스 심볼 표기로 저장)
실행: python -m collectors.xex_funding   (이미 받은 심볼은 건너뜀, --force 로 재수집)"""
from __future__ import annotations

import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import polars as pl
import requests

RAW = Path("D:/crypto-data/raw/xex_funding")
PANEL = "D:/crypto-data/panel/daily.parquet"


def symbols(since: date, top: int | None = None) -> list[str]:
    """since 이후 상위 50 에 들어간 종목, top 이면 머문 일수 상위 top 개만."""
    c = (pl.scan_parquet(PANEL).filter(pl.col("in_top50") & (pl.col("date") >= since))
           .group_by("symbol").len().sort("len", descending=True).collect())
    return (c.head(top) if top else c)["symbol"].to_list()


def bybit(sym: str) -> list[tuple[int, float]]:
    out, end = [], None
    while True:
        p = {"category": "linear", "symbol": sym, "limit": 200}
        if end:
            p["endTime"] = end
        r = requests.get("https://api.bybit.com/v5/market/funding/history", params=p, timeout=20).json()
        rows = (r.get("result") or {}).get("list") or []
        if not rows:
            return out
        out += [(int(x["fundingRateTimestamp"]), float(x["fundingRate"])) for x in rows]
        end = min(int(x["fundingRateTimestamp"]) for x in rows) - 1
        time.sleep(0.12)


def hl_coin(sym: str) -> str:
    base = sym.removesuffix("USDT")
    return "k" + base[4:] if base.startswith("1000") else base


def hyperliquid(sym: str, start_ms: int = 1_683_000_000_000) -> list[tuple[int, float]]:
    out, t = [], start_ms
    while True:
        for _ in range(5):
            resp = requests.post("https://api.hyperliquid.xyz/info", timeout=20,
                                 json={"type": "fundingHistory", "coin": hl_coin(sym), "startTime": t})
            if resp.status_code != 429:
                break
            time.sleep(10)
        rows = resp.json() if resp.ok else []
        if not isinstance(rows, list) or not rows:
            return out
        out += [(int(x["time"]), float(x["fundingRate"])) for x in rows]
        if len(rows) < 500:
            return out
        t = max(int(x["time"]) for x in rows) + 1
        time.sleep(1.2)   # ponytail: 고정 대기, 레이트리밋(가중치 1200/분) 넘으면 429 재시도로 버팀


def run(venue: str, syms: list[str], force: bool = False) -> None:
    d = RAW / venue
    d.mkdir(parents=True, exist_ok=True)
    fetch = bybit if venue == "bybit" else hyperliquid
    todo = [s for s in syms if force or not (d / f"{s}.parquet").exists()]

    def one(s: str) -> None:
        try:
            rows = fetch(s)
        except Exception as e:  # 네트워크 오류는 다음 실행에서 이어받기
            print(f"{venue} {s} error {e}", flush=True)
            return
        pl.DataFrame(rows, schema={"ts": pl.Int64, "rate": pl.Float64}, orient="row").unique("ts").sort("ts").write_parquet(d / f"{s}.parquet")
        print(f"{venue} {s} {len(rows)}", flush=True)

    # 바이빗은 공개 레이트리밋이 넉넉해 8 병렬, 하이퍼리퀴드는 가중치 제한(1200/분)이라 순차
    with ThreadPoolExecutor(8 if venue == "bybit" else 1) as ex:
        list(ex.map(one, todo))


if __name__ == "__main__":
    force = "--force" in sys.argv
    venues = [v for v in ("bybit", "hyperliquid") if v in sys.argv] or ["bybit", "hyperliquid"]
    for v in venues:
        run(v, symbols(date(2021, 1, 1)) if v == "bybit" else symbols(date(2023, 5, 1), top=30), force)


# ---- 최근 구간만(공개 REST 이력 한계: OKX ~3개월, 게이트 180일) — 다거래소 비교용
RECENT_MS = int(time.time() * 1000) - 85 * 86_400_000


def _base(sym: str) -> str:
    b = sym.removesuffix("USDT")
    return b[4:] if b.startswith("1000") else b   # 펀딩'율'은 계약 단위와 무관


def okx(sym: str) -> list[tuple[int, float]]:
    out, after = [], None
    while True:
        p = {"instId": f"{_base(sym)}-USDT-SWAP", "limit": 100}
        if after:
            p["after"] = after
        rows = requests.get("https://www.okx.com/api/v5/public/funding-rate-history", params=p, timeout=20).json().get("data") or []
        if not rows:
            return out
        out += [(int(x["fundingTime"]), float(x["realizedRate"] or x["fundingRate"])) for x in rows]
        after = min(int(x["fundingTime"]) for x in rows)
        if after < RECENT_MS:
            return out
        time.sleep(0.25)


def bitget(sym: str) -> list[tuple[int, float]]:
    out = []
    for name in (f"{_base(sym)}USDT", sym):
        for page in range(1, 30):
            r = requests.get("https://api.bitget.com/api/v2/mix/market/history-fund-rate", timeout=20,
                             params={"symbol": name, "productType": "usdt-futures", "pageSize": 100, "pageNo": page}).json()
            rows = r.get("data") or []
            if not rows:
                break
            out += [(int(x["fundingTime"]), float(x["fundingRate"])) for x in rows]
            if min(int(x["fundingTime"]) for x in rows) < RECENT_MS:
                break
            time.sleep(0.1)
        if out:
            return out
    return out


def gate(sym: str) -> list[tuple[int, float]]:
    rows = requests.get("https://api.gateio.ws/api/v4/futures/usdt/funding_rate", timeout=20,
                        params={"contract": f"{_base(sym)}_USDT", "limit": 1000, "from": RECENT_MS // 1000}).json()
    return [(int(x["t"]) * 1000, float(x["r"])) for x in rows] if isinstance(rows, list) else []


def run_recent(venue: str, syms: list[str]) -> None:
    d = RAW / venue
    d.mkdir(parents=True, exist_ok=True)
    fetch = {"okx": okx, "bitget": bitget, "gate": gate}[venue]

    def one(s: str) -> None:
        try:
            rows = fetch(s)
        except Exception as e:
            print(f"{venue} {s} error {e}", flush=True)
            return
        if rows:
            pl.DataFrame(rows, schema={"ts": pl.Int64, "rate": pl.Float64}, orient="row").unique("ts").sort("ts").write_parquet(d / f"{s}.parquet")
        print(f"{venue} {s} {len(rows)}", flush=True)

    with ThreadPoolExecutor(4) as ex:
        list(ex.map(one, syms))
