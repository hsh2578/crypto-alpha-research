"""거래소 간 가격 차익 — 2025~26 실데이터 탐침. 어떤 방식이 지금 시장에서 수수료를 넘는지 먼저 잰다.
데이터: 공개 체결 아카이브만(호가 없음). 바이낸스 aggTrades(기준) + 바이빗·OKX 무기한 체결.
기준 호가 추정: 바이낸스 매도주도 체결가 = 매수호가, 매수주도 체결가 = 매도호가(직전 값 유지) → 중간가 m, 반쪽 스프레드 h.
두 방식(수수료 VIP0: 바이낸스 테이커 5.0 / 바이빗 테이커 5.5·메이커 2.0 / OKX 테이커 5.0·메이커 2.0 bp):
 A. 테이커–테이커(S1): 상대 거래소 체결가의 기준 대비 괴리 dev 가 최근 10분 중앙값보다 비용 이상 벌어지면 양쪽 시장가 진입,
    괴리가 중앙값으로 돌아오거나 10분 지나면 양쪽 시장가 청산. 실제 체결된 가격(진입 bid/청산 ask)으로 계산.
 B. 메이커–테이커(XEMM, S2/S3): 상대 거래소에 기준 중간가(지연 ℓq 전 값) × (1 ∓ θ) 지정가. 그 가격을 '관통'한 반대 체결이 나오면 체결,
    ℓh 뒤 바이낸스에서 시장가 헤지. 손익 = 기준 헤지가 대비 체결가 − 수수료. center = 중간가(S2) 또는 중간가×(1+10분 중앙 괴리)(S3).
    한 방향 1초에 1회, 재고 상한 5단위(넘으면 그 방향 호가 중단), 종료 시 남은 재고는 그때 괴리로 평가.
실행: python -m research.xex_probe → results/xex_probe_v1.md (원본은 처리 후 삭제)"""
from __future__ import annotations

import gzip
import io
import sys
import zipfile
from pathlib import Path

import numpy as np
import polars as pl
import requests

RAW = Path("D:/crypto-data/raw/xex_trades")
COINS = ["SOL", "DOGE", "SUI", "WIF", "ARB", "OP", "APT", "TIA", "ENA", "ONDO", "WLD", "ORDI", "TRUMP", "XRP"]
DAYS = ["2025-10-10", "2026-03-16", "2026-07-15", "2026-11-26"]
FEE = {"bybit": (5.5, 2.0), "okx": (5.0, 2.0), "gate": (5.0, 2.0)}      # (테이커, 메이커) bp
HUB_T = 5.0
import os
LQ, LH = int(os.environ.get("XP_LQ", 100)), int(os.environ.get("XP_LH", 200))   # 호가 갱신 지연, 헤지 지연 ms
THETAS = [5, 10, 15, 20, 30, 50]
Q = 1000.0                                          # 체결 1회 달러


def _get(url: str) -> bytes | None:
    r = requests.get(url, timeout=120)
    return r.content if r.status_code == 200 else None


def load(venue: str, coin: str, day: str) -> pl.DataFrame | None:
    """ts(ms), px, sell(bool: 매도 주도) — 공통 형식."""
    if venue == "binance":
        b = _get(f"https://data.binance.vision/data/futures/um/daily/aggTrades/{coin}USDT/{coin}USDT-aggTrades-{day}.zip")
        if b is None:
            return None
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            d = pl.read_csv(z.read(z.namelist()[0]), columns=["price", "transact_time", "is_buyer_maker"])
        return d.select(pl.col("transact_time").alias("ts"), pl.col("price").alias("px"), pl.col("is_buyer_maker").alias("sell"))
    if venue == "bybit":
        b = _get(f"https://public.bybit.com/trading/{coin}USDT/{coin}USDT{day}.csv.gz")
        if b is None:
            return None
        d = pl.read_csv(gzip.decompress(b), columns=["timestamp", "side", "price", "RPI"])
        d = d.filter(pl.col("RPI") == 0)            # 소매 전용 RPI 호가 체결은 우리 주문이 못 받음
        return d.select((pl.col("timestamp") * 1000).cast(pl.Int64).alias("ts"), pl.col("price").alias("px"),
                        (pl.col("side") == "Sell").alias("sell"))
    if venue == "okx":   # OKX 일 파일은 UTC+8 기준 → 전날·당일 두 파일에서 UTC 하루를 자른다
        out = []
        from datetime import date, timedelta
        for dd in (day, (date.fromisoformat(day) + timedelta(days=1)).isoformat()):
            b = _get(f"https://static.okx.com/cdn/okex/traderecords/trades/daily/{dd.replace('-', '')}/{coin}-USDT-SWAP-trades-{dd}.zip")
            if b is None:
                return None
            with zipfile.ZipFile(io.BytesIO(b)) as z:
                out.append(pl.read_csv(z.read(z.namelist()[0]), columns=["side", "price", "created_time"]))
        d = pl.concat(out)
        t0 = int(pl.Series([day]).str.to_datetime("%Y-%m-%d").dt.epoch("ms")[0])
        d = d.filter((pl.col("created_time") >= t0) & (pl.col("created_time") < t0 + 86_400_000))
        return d.select(pl.col("created_time").alias("ts"), pl.col("price").alias("px"), (pl.col("side") == "sell").alias("sell"))
    if venue == "gate":   # 월 파일(ts 초, id, price, size: 음수 = 매도 주도) — 받은 달은 캐시
        m = day[:7].replace("-", "")
        f = RAW / "gate" / f"{coin}_{m}.csv.gz"
        if not f.exists():
            b = _get(f"https://download.gatedata.org/futures_usdt/trades/{m}/{coin}_USDT-{m}.csv.gz")
            if b is None:
                return None
            f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(b)
        d = pl.read_csv(gzip.decompress(f.read_bytes()), has_header=False, new_columns=["t", "id", "px", "size"])
        t0 = int(pl.Series([day]).str.to_datetime("%Y-%m-%d").dt.epoch("ms")[0])
        d = d.with_columns((pl.col("t") * 1000).cast(pl.Int64).alias("ts")).filter((pl.col("ts") >= t0) & (pl.col("ts") < t0 + 86_400_000))
        return d.select("ts", "px", (pl.col("size") < 0).alias("sell"))
    raise ValueError(venue)


def hub_quotes(h: pl.DataFrame) -> tuple[np.ndarray, np.ndarray, float]:
    """바이낸스 체결로 추정한 (ts, mid) 와 반쪽 스프레드 중앙값(bp)."""
    q = h.sort("ts").with_columns(pl.when(pl.col("sell")).then(pl.col("px")).alias("bid"),
                                  pl.when(~pl.col("sell")).then(pl.col("px")).alias("ask")).with_columns(
        pl.col("bid").forward_fill(), pl.col("ask").forward_fill()).drop_nulls(["bid", "ask"])
    q = q.with_columns(pl.when(pl.col("ask") >= pl.col("bid")).then((pl.col("bid") + pl.col("ask")) / 2).otherwise(pl.col("px")).alias("mid"))
    hs = q.filter(pl.col("ask") > pl.col("bid")).select(((pl.col("ask") - pl.col("bid")) / 2 / pl.col("mid") * 1e4).median()).item() or 0.5
    return q["ts"].to_numpy(), q["mid"].to_numpy(), float(min(hs, 20.0))


def at(ts: np.ndarray, v: np.ndarray, t: np.ndarray) -> np.ndarray:
    i = np.clip(np.searchsorted(ts, t, side="right") - 1, 0, len(ts) - 1)
    return v[i]


def prep(sp: pl.DataFrame, hts, hmid) -> pl.DataFrame:
    s = sp.sort("ts")
    t = s["ts"].to_numpy()
    m_now, m_q, m_h = at(hts, hmid, t), at(hts, hmid, t - LQ), at(hts, hmid, t + LH)
    age = t - at(hts, hts, t)                       # 기준 체결이 얼마나 오래됐나(ms) — 오래되면 기준가가 낡음
    s = s.with_columns(pl.Series("m_q", m_q), pl.Series("m_h", m_h), pl.Series("age", age),
                       pl.Series("dev", (s["px"].to_numpy() / m_now - 1) * 1e4))
    # 10분 중앙 괴리(과거만): 1초 묶음 중앙값의 롤링 중앙값
    sec = s.group_by((pl.col("ts") // 1000).alias("sec")).agg(pl.col("dev").median()).sort("sec")
    sec = sec.with_columns(pl.col("dev").rolling_median(window_size=600, min_samples=60).shift(1).alias("off"))
    return s.with_columns((pl.col("ts") // 1000).alias("sec")).join(sec.select("sec", "off"), on="sec", how="left").drop_nulls("off")


def xemm(s: pl.DataFrame, theta: float, center_off: bool, hub_h: float, maker: float, close_cost: float = 5.5, through: bool = True) -> dict:
    """상대 거래소 메이커 + 바이낸스 테이커 헤지. 반환: 체결 수, 체결당 평균 손익 bp, 총손익 $."""
    px, sell, mq, mh, off, ts = (s[c].to_numpy() for c in ("px", "sell", "m_q", "m_h", "off", "ts"))
    c = mq * (1 + off / 1e4) if center_off else mq
    bid, ask = c * (1 - theta / 1e4), c * (1 + theta / 1e4)
    hit_b = sell & ((px < bid) if through else (px <= bid))      # 매도 주도 체결이 내 매수호가 관통
    hit_a = ~sell & ((px > ask) if through else (px >= ask))
    pnl, n, inv, last = [], 0, 0, {1: -10**18, -1: -10**18}
    for i in np.flatnonzero(hit_b | hit_a):
        d = 1 if hit_b[i] else -1                                  # +1: 상대 거래소 매수, 바이낸스 매도 헤지
        if ts[i] - last[d] < 1000 or (inv + d) * d > 5:
            continue
        last[d] = ts[i]; inv += d
        fill = bid[i] if d == 1 else ask[i]
        hedge = mh[i] * (1 - d * hub_h / 1e4)
        pnl.append(d * (hedge / fill - 1) * 1e4 - maker - HUB_T)
        n += 1
    if inv:   # ponytail: 남은 재고는 양쪽 시장가 청산 비용만 차감(그때 괴리 손익은 무시). 재고 상한 5단위라 영향 작음
        pnl.append(-abs(inv) * (close_cost + HUB_T + hub_h))
    a = np.array(pnl) if pnl else np.array([0.0])
    return {"n": n, "bp": float(a[:n].mean()) if n else float("nan"), "usd": float(a.sum() * Q / 1e4)}


def taker(s: pl.DataFrame, hub_h: float, fee_t: float, lat: int = 0, max_age: int = 10**9) -> dict:
    """양쪽 시장가: dev−off 가 왕복비용 이상 벌어지면 진입, off 로 돌아오거나 600초 뒤 청산.
    lat>0 이면 결정 lat ms 뒤 같은 방향의 첫 체결가로 실제 체결(지연 반영). 기준가가 max_age ms 넘게 낡았으면 진입 안 함."""
    sell, dev, off, ts, age = (s[c].to_numpy() for c in ("sell", "dev", "off", "ts", "age"))
    cost = 2 * (fee_t + HUB_T) + 2 * hub_h
    x = dev - off
    N = len(ts)
    nxt = {True: np.flatnonzero(sell), False: np.flatnonzero(~sell)}

    def fill(k: int, side_sell: bool) -> int:          # k 뒤 lat ms 이후 해당 방향 첫 체결
        idx = nxt[side_sell]
        p = np.searchsorted(ts[idx], ts[k] + lat, side="left")
        return int(idx[p]) if p < len(idx) else -1

    pnl, i = [], 0
    while i < N:
        if age[i] <= max_age and sell[i] and x[i] > cost:
            d = -1                                     # 상대 거래소 매도(매수호가), 바이낸스 매수
        elif age[i] <= max_age and (not sell[i]) and x[i] < -cost:
            d = 1
        else:
            i += 1; continue
        e = fill(i, d == -1) if lat else i
        if e < 0:
            break
        j = e + 1
        while j < N and ts[j] - ts[e] < 600_000 and not ((d == -1 and not sell[j] and x[j] <= 0) or (d == 1 and sell[j] and x[j] >= 0)):
            j += 1
        j = min(j, N - 1)
        c = fill(j, d == 1) if lat else j              # 청산: d=-1 이면 상대 거래소 매수(매도호가 = 매수주도 체결)
        if c < 0:
            c = j
        pnl.append(-d * (dev[e] - dev[c]) - 2 * (fee_t + HUB_T) - 2 * hub_h)
        i = c + 1
    a = np.array(pnl)
    return {"n": len(a), "bp": float(a.mean()) if len(a) else float("nan"), "usd": float(a.sum() * Q / 1e4) if len(a) else 0.0}


def main() -> None:
    days = sys.argv[1:] or DAYS
    rows = []
    for day in days:
        for coin in COINS:
            hub = load("binance", coin, day)
            if hub is None:
                print("skip hub", coin, day, flush=True); continue
            hts, hmid, hh = hub_quotes(hub)
            del hub
            for v in os.environ.get("XP_VENUES", "bybit,okx").split(","):
                sp = load(v, coin, day)
                if sp is None or sp.height < 1000:
                    print("skip", v, coin, day, flush=True); continue
                s = prep(sp, hts, hmid)
                ft, fm = FEE[v]
                r = {"day": day, "coin": coin, "venue": v, "trades": s.height, "hub_h": hh,
                     "dev_med": s["dev"].median(), "dev_absq99": (s["dev"] - s["off"]).abs().quantile(0.99)}
                tk = taker(s, hh, ft)
                r.update({"tk_n": tk["n"], "tk_bp": tk["bp"], "tk_usd": tk["usd"]})
                tl = taker(s, hh, ft, lat=LH, max_age=1000)
                r.update({"tl_n": tl["n"], "tl_bp": tl["bp"], "tl_usd": tl["usd"]})
                for th in THETAS:
                    for co, tag in ((False, "S2"), (True, "S3")):
                        x = xemm(s, th, co, hh, fm, ft)
                        r.update({f"{tag}_{th}_n": x["n"], f"{tag}_{th}_bp": x["bp"], f"{tag}_{th}_usd": x["usd"]})
                rows.append(r)
                print(day, coin, v, f"tk {tk['n']} {tk['bp']:+.1f}bp tl {tl['n']} {tl['bp']:+.1f}bp ${tl['usd']:+.0f}", " ".join(f"S3θ{th}:{r[f'S3_{th}_n']}/{r[f'S3_{th}_bp']:+.1f}" for th in THETAS), flush=True)
    out = pl.DataFrame(rows)
    RAW.mkdir(parents=True, exist_ok=True)
    out.write_parquet(RAW / f"probe_{'_'.join(days)}_{os.environ.get('XP_VENUES', 'bybit,okx').replace(',', '-')}_lq{LQ}_lh{LH}.parquet")
    print(out)


if __name__ == "__main__":
    main()
