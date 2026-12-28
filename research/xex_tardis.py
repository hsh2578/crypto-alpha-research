"""확인 검정 — Tardis 무료 과거 호가(매월 1일, 틱 단위 최우선 호가+잔량)로 '2군 거래소 × 신규 고변동 코인' 가설(H3)을 검증한다.
코인 선택(결과를 보기 전에 고정한 규칙, 매월 1일 직전 데이터만): 바이낸스 USDT 무기한 중
  상장 180일 이내 · 전일 거래대금 ≥ 500만 달러 · 7일 실현 변동성 상위 30% → 거래대금 순 상위 12개. 비교군: SOL·XRP·DOGE.
거래소: 기준 바이낸스(binance-futures), 대형 바이빗·OKX, 2군 Gate·MEXC (XT 는 Tardis 에 없음).
시뮬레이션: 100ms 격자(각 거래소 마지막 호가, 2초 넘게 갱신 없으면 제외). 쌍별 평소 괴리 = 직전 10분 중앙값.
  실제 체결 가능한 초과 괴리 g 가 왕복 테이커 비용을 넘으면 진입 결정 → 지연 L 뒤 그 시점 호가·잔량으로 양쪽 시장가 체결
  (체결 금액 = min($1,000, 두 최우선 잔량)), 괴리가 평소로 돌아오거나 10분 지나면 청산 결정 → L 뒤 체결. 지연 0·100·300·1000ms.
실행: python -m research.xex_tardis → D:/crypto-data/raw/xex_tardis/res_*.parquet, --report → results/xex_tardis_v1.md"""
from __future__ import annotations

import gzip
import io
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import polars as pl
import requests

OUT = Path("D:/crypto-data/raw/xex_tardis")
DAYS = [date(y, m, 1) for y in (2025, 2026) for m in range(1, 13) if date(y, m, 1) <= date(2026, 11, 1)]
VENUES = {"bybit": ("bybit", "{c}USDT", 5.5), "okx": ("okex-swap", "{c}-USDT-SWAP", 5.0),
          "gate": ("gate-io-futures", "{c}_USDT", 5.0), "mexc": ("mexc-futures", "{c}_USDT", 2.0)}   # 테이커 bp, VIP0 가정(실험 전 확인)
HUB_T = 5.0
LATS = [0, 100, 300, 1000]
N_USD = 1000.0
CONTROL = ["SOL", "XRP", "DOGE"]
CS: dict[str, dict[str, float]] = {}


def select(d: date) -> list[str]:
    k = pl.scan_parquet("D:/crypto-data/raw/um_klines_1d/**/*.parquet", hive_partitioning=True).select(
        "symbol", "ts", "close", "quote_volume").filter(pl.col("ts") < int(pl.Series([d]).cast(pl.Datetime("ms")).dt.epoch("ms")[0])).collect()
    k = k.sort("symbol", "ts").with_columns(pl.col("close").log().diff().over("symbol").alias("r"))
    g = k.group_by("symbol").agg(pl.col("ts").min().alias("first"), pl.col("ts").max().alias("last"),
                                 pl.col("quote_volume").last().alias("qv"), pl.col("r").tail(7).std().alias("vol7"))
    t_prev = int(pl.Series([d - timedelta(days=1)]).cast(pl.Datetime("ms")).dt.epoch("ms")[0])
    meta = pl.read_parquet("D:/crypto-data/meta/symbols.parquet").filter(
        (pl.col("underlying_type") == "COIN") & (pl.col("contract_type") == "PERPETUAL")).select("symbol")   # 주식·상품·지수 토큰 제외(유니버스 규칙)
    g = g.join(meta, on="symbol").filter((pl.col("last") == t_prev) & pl.col("symbol").str.ends_with("USDT") & pl.col("vol7").is_not_null()
                                         & pl.col("symbol").str.contains(r"^[A-Z0-9]+USDT$"))
    cut = g["vol7"].quantile(0.7)
    s = g.filter(((t_prev - pl.col("first")) <= 180 * 86_400_000) & (pl.col("qv") >= 5e6) & (pl.col("vol7") >= cut)).sort("qv", descending=True)
    return [x.removesuffix("USDT") for x in s["symbol"].head(12).to_list()]


def contract_sizes() -> None:
    import ccxt
    for v, eid in (("okx", "okx"), ("gate", "gate"), ("mexc", "mexc"), ("bybit", "bybit")):
        ex = getattr(ccxt, eid)({"options": {"defaultType": "swap"}})
        ex.load_markets()
        CS[v] = {m["base"]: float(m.get("contractSize") or 1) for m in ex.markets.values()
                 if m.get("swap") and m.get("linear") and m.get("quote") == "USDT"}


def fetch(exch: str, sym: str, d: date) -> pl.DataFrame | None:
    u = f"https://datasets.tardis.dev/v1/{exch}/quotes/{d.year}/{d.month:02d}/{d.day:02d}/{sym}.csv.gz"
    r = requests.get(u, timeout=300)
    if r.status_code != 200 or len(r.content) < 100:
        return None
    df = pl.read_csv(gzip.decompress(r.content), columns=["timestamp", "ask_amount", "ask_price", "bid_price", "bid_amount"])
    return df.drop_nulls().filter((pl.col("ask_price") > 0) & (pl.col("bid_price") > 0))


def grid(df: pl.DataFrame, t0: int, cs: float):
    """100ms 격자 위 (bid, ask, bid$, ask$), 2초 넘게 낡으면 nan."""
    ts = df["timestamp"].to_numpy() // 1000          # μs → ms
    g = t0 + np.arange(864_000) * 100
    i = np.searchsorted(ts, g, side="right") - 1
    ok = (i >= 0)
    i = np.clip(i, 0, len(ts) - 1)
    stale = ~ok | ((g - ts[i]) > 2000)
    out = []
    for c in ("bid_price", "ask_price"):
        a = df[c].to_numpy()[i].astype(float); a[stale] = np.nan; out.append(a)
    bq = df["bid_amount"].to_numpy()[i] * cs * out[0]
    aq = df["ask_amount"].to_numpy()[i] * cs * out[1]
    return out[0], out[1], bq, aq


def simulate(H, S, fee_s: float) -> dict[int, dict]:
    hb, ha, hbq, haq = H
    sb, sa, sbq, saq = S
    mg = np.log((sb + sa) / (hb + ha))
    sec = mg[::10]
    off_s = pl.Series(sec).fill_nan(None).rolling_median(window_size=600, min_samples=60).shift(1).to_numpy()
    off = np.repeat(off_s, 10)[: len(mg)]
    up = np.log(sb / ha) - off          # 상대 매도·기준 매수
    dn = np.log(hb / sa) + off          # 상대 매수·기준 매도
    cost = 2 * (fee_s + HUB_T) / 1e4
    res = {}
    with np.errstate(invalid="ignore"):
        cand = np.flatnonzero((up > cost) | (dn > cost))
        for L in LATS:
            k = L // 100
            pnl, usd, i_next = [], [], 0
            for i in cand:
                if i < i_next:
                    continue
                d = -1 if up[i] > cost else 1           # -1: 상대 매도 / 기준 매수
                e = i + k
                if e >= len(mg) or np.isnan(sb[e]) or np.isnan(hb[e]):
                    continue
                size = min(N_USD, sbq[e] if d == -1 else saq[e], haq[e] if d == -1 else hbq[e])
                if not size >= 100:
                    i_next = i + 10; continue
                ent = (np.log(sb[e] / ha[e]) if d == -1 else np.log(hb[e] / sa[e]))
                # 청산 결정: 실행 가능한 반대 방향 괴리가 평소(off)로 돌아옴, 또는 10분
                seg = slice(e + 1, min(e + 6000, len(mg)))
                back = (np.log(sa[seg] / hb[seg]) - off[seg] <= 0) if d == -1 else (np.log(ha[seg] / sb[seg]) + off[seg] <= 0)
                j = e + 1 + (int(np.argmax(back)) if back.any() else (seg.stop - seg.start - 1))
                x = min(j + k, len(mg) - 1)
                while x < len(mg) - 1 and (np.isnan(sa[x]) or np.isnan(hb[x])):
                    x += 1
                ex_ = (np.log(sa[x] / hb[x]) if d == -1 else np.log(ha[x] / sb[x]))
                p = (ent - ex_) * 1e4 - 2 * (fee_s + HUB_T)
                pnl.append(p); usd.append(p / 1e4 * size)
                i_next = x + 1
            res[L] = {"n": len(pnl), "bp": float(np.mean(pnl)) if pnl else np.nan, "usd": float(np.sum(usd))}
    return res


def job(d: date, coin: str, group: str) -> list[dict]:
    t0 = int(pl.Series([d]).cast(pl.Datetime("ms")).dt.epoch("ms")[0])
    h = fetch("binance-futures", f"{coin}USDT", d)
    if h is None:
        return []
    H = grid(h, t0, 1.0)
    del h
    rows = []
    for v, (exch, fmt, fee) in VENUES.items():
        s = fetch(exch, fmt.format(c=coin), d)
        if s is None or s.height < 1000:
            continue
        S = grid(s, t0, CS.get(v, {}).get(coin, 1.0))
        ratio = np.nanmedian((S[0] + S[1]) / (H[0] + H[1]))
        if not (0.95 < ratio < 1.05):             # 단위 배수·다른 코인
            continue
        r = simulate(H, S, fee)
        for L, x in r.items():
            rows.append({"day": str(d), "coin": coin, "group": group, "venue": v, "lat": L, **x})
    print(d, coin, group, " ".join(f"{r['venue']}/{r['lat']}:{r['n']}/{r['bp']:+.1f}" for r in rows if r["lat"] in (0, 300)), flush=True)
    return rows


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    contract_sizes()
    tasks = []
    for d in DAYS:
        sel = select(d)
        print(d, "선택:", sel, flush=True)
        tasks += [(d, c, "rule") for c in sel] + [(d, c, "control") for c in CONTROL]
    with ThreadPoolExecutor(max_workers=int(os.environ.get("XT_WORKERS", 4))) as pool:
        for i, rows in enumerate(pool.map(lambda t: job(*t), tasks)):
            if rows:
                pl.DataFrame(rows).write_parquet(OUT / f"res_{i:04d}.parquet")


def report() -> None:
    d = pl.read_parquet(OUT / "res_*.parquet")
    md = ["# 확인 검정 v1 — Tardis 매월 1일 호가", "", __doc__ or "", "",
          f"표본: {d['day'].n_unique()}일, 규칙 코인 {d.filter(pl.col('group') == 'rule')['coin'].n_unique()}종(중복 제외)", ""]
    agg = d.group_by("group", "venue", "lat").agg(pl.col("n").sum(), ((pl.col("bp").fill_nan(0) * pl.col("n")).sum() / pl.col("n").sum()).alias("bp"),
                                                   pl.col("usd").sum(), pl.col("day").n_unique().alias("days"))
    # 일별 $ 의 평균과 t (거래일 단위)
    dd = d.group_by("group", "venue", "lat", "day").agg(pl.col("usd").sum())
    st = dd.group_by("group", "venue", "lat").agg(pl.col("usd").mean().alias("usd_day"), (pl.col("usd").mean() / (pl.col("usd").std() / pl.col("usd").len().sqrt())).alias("t"))
    agg = agg.join(st, on=["group", "venue", "lat"]).sort("group", "venue", "lat")
    md += ["| 코인군 | 거래소 | 지연 | 거래 수 | 거래당 순손익 bp | 총손익 $ | 하루 평균 $ | t(일 단위) |", "|---|---|---|---|---|---|---|---|"]
    for r in agg.iter_rows(named=True):
        md.append(f"| {'규칙(신규·고변동)' if r['group'] == 'rule' else '비교군'} | {r['venue']} | {r['lat']}ms | {r['n']:,} | {r['bp']:+.1f} | {r['usd']:+,.0f} | {r['usd_day']:+,.1f} | {r['t']:+.1f} |")
    Path("results/xex_tardis_v1.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    report() if "--report" in sys.argv else main()
