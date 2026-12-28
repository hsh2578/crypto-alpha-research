"""연구 ① 지연별 수익성 — 거래소 간 차익이 '얼마나 빨라야' 수익인가.
데이터: Tardis 무료 과거 호가(매월 1일, 틱 단위 최우선 호가+잔량), 2025-01~2026-11 23일. 코인 = xex_tardis.select 규칙(결과 전 고정).
방식(이벤트 단위, ms 해상도): 두 거래소 호가 갱신 시각을 합친 모든 시점에서 실제 체결 가능한 초과 괴리 g(직전 10분 중앙 괴리 제외)가
  진입 비용(왕복 테이커 수수료)을 넘으면 진입 결정 → 정확히 L ms 뒤 각 거래소의 그 시점 호가·잔량으로 양쪽 시장가 체결
  (금액 = min($1,000, 두 최우선 잔량)) → 괴리가 평소로 돌아오는 첫 시점(또는 10분)에 청산 결정 → L ms 뒤 체결.
지연 L = 0,1,5,10,20,50,100,300,1000ms. 수수료 시나리오: base(VIP0: 바이낸스 5.0, 바이빗 5.5, OKX·Gate 5.0, MEXC 2.0bp 테이커)
  / low(모든 다리 테이커 2.0bp — 상위 등급·리베이트 수준 가정).
시각 기준: 거래소가 찍은 시각(timestamp) = 거래소 옆에 있는 관찰자 가정. XL_TS=local_timestamp 로 Tardis 수신 시각 기준 강건성 확인.
거래별 기록(진입 시각·방향·체결 금액·총손익·수수료) → D:/crypto-data/raw/xex_latency/*.parquet
실행: python -m research.xex_latency / --report → results/xex_latency_v1.md"""
from __future__ import annotations

import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import polars as pl

from research import xex_tardis as xt

OUT = Path("D:/crypto-data/raw/xex_latency")
LATS = [0, 1, 5, 10, 20, 50, 100, 300, 1000]
FEES = {"base": None, "low": 2.0}
TS = os.environ.get("XL_TS", "timestamp")
STALE = 2000


def stream(df: pl.DataFrame):
    t = (df[TS].to_numpy() // 1000).astype(np.int64)          # μs → ms
    o = np.argsort(t, kind="stable")
    return t[o], *(df[c].to_numpy()[o].astype(float) for c in ("bid_price", "ask_price", "bid_amount", "ask_amount"))


def at(s, t, cs: float):
    """시각 배열 t 에서의 (bid, ask, bid$, ask$), 2초 넘게 낡았으면 nan."""
    ts, b, a, bq, aq = s
    i = np.searchsorted(ts, t, side="right") - 1
    ok = (i >= 0)
    i = np.clip(i, 0, len(ts) - 1)
    bad = ~ok | ((t - ts[i]) > STALE)
    B, A = b[i].copy(), a[i].copy()
    B[bad] = np.nan; A[bad] = np.nan
    return B, A, bq[i] * cs * B, aq[i] * cs * A


def simulate(H, S, cs: float, fee_s: float, fee_h: float) -> list[dict]:
    T = np.unique(np.concatenate([H[0], S[0]]))
    hb, ha, _, _ = at(H, T, 1.0)
    sb, sa, _, _ = at(S, T, cs)
    with np.errstate(invalid="ignore", divide="ignore"):
        mg = np.log((sb + sa) / (hb + ha))
        sec = T // 1000
        s = pl.DataFrame({"sec": sec, "mg": mg}).drop_nans().group_by("sec").agg(pl.col("mg").last()).sort("sec")
        s = s.with_columns(pl.col("mg").rolling_median(window_size=600, min_samples=60).shift(1).alias("off"))
        off = np.full(len(T), np.nan)
        idx = np.searchsorted(s["sec"].to_numpy(), sec)
        valid = idx < s.height
        off[valid] = s["off"].to_numpy()[idx[valid]]
        up = np.log(sb / ha) - off                                  # 상대 매도·기준 매수
        dn = np.log(hb / sa) + off                                  # 상대 매수·기준 매도
        exu = np.log(sa / hb) - off                                 # up 포지션 청산 시 괴리(≤0 이면 복귀)
        exd = np.log(ha / sb) + off
    cost = 2 * (fee_s + fee_h) / 1e4
    cand = np.flatnonzero((up > cost) | (dn > cost))
    out = []
    for L in LATS:
        i_next = 0
        for i in cand:
            if i < i_next:
                continue
            d = -1 if up[i] > cost else 1
            te = np.array([T[i] + L])
            Hb, Ha, Hbq, Haq = at(H, te, 1.0)
            Sb, Sa, Sbq, Saq = at(S, te, cs)
            if np.isnan(Hb[0]) or np.isnan(Sb[0]):
                continue
            size = min(1000.0, (Sbq if d == -1 else Saq)[0], (Haq if d == -1 else Hbq)[0])
            if not size >= 100:
                i_next = np.searchsorted(T, T[i] + 1000); continue
            ent = np.log(Sb[0] / Ha[0]) if d == -1 else np.log(Hb[0] / Sa[0])
            j0 = np.searchsorted(T, te[0], side="right")
            j1 = np.searchsorted(T, te[0] + 600_000)
            back = (exu if d == -1 else exd)[j0:j1] <= 0
            j = j0 + int(np.argmax(back)) if back.any() else max(j1 - 1, j0)
            if j >= len(T):
                break
            tx = np.array([T[j] + L])
            Hb2, Ha2, _, _ = at(H, tx, 1.0)
            Sb2, Sa2, _, _ = at(S, tx, cs)
            if np.isnan(Hb2[0]) or np.isnan(Sb2[0]):
                i_next = j + 1; continue
            ex = np.log(Sa2[0] / Hb2[0]) if d == -1 else np.log(Ha2[0] / Sb2[0])
            gross = (ent - ex) * 1e4
            out.append({"lat": L, "t": int(T[i]), "hold_ms": int(tx[0] - te[0]), "dir": d, "usd": float(size),
                        "gross_bp": float(gross), "fee_bp": 2 * (fee_s + fee_h)})
            i_next = np.searchsorted(T, tx[0], side="right")
    return out


def job(d, coin: str, group: str) -> pl.DataFrame | None:
    h = xt.fetch("binance-futures", f"{coin}USDT", d)
    if h is None or h.height < 1000:
        return None
    H = stream(h); del h
    rows = []
    for v, (exch, fmt, fee) in xt.VENUES.items():
        s = xt.fetch(exch, fmt.format(c=coin), d)
        if s is None or s.height < 1000:
            continue
        cs = xt.CS.get(v, {}).get(coin, 1.0)
        S = stream(s); del s
        hm = np.nanmedian((H[1] + H[2])[::max(1, len(H[1]) // 5000)])
        sm = np.nanmedian((S[1] + S[2])[::max(1, len(S[1]) // 5000)])
        if not (0.95 < sm / hm < 1.05):
            continue
        for fname, f in FEES.items():
            fs, fh = (fee, xt.HUB_T) if f is None else (f, f)
            for r in simulate(H, S, cs, fs, fh):
                rows.append({"day": str(d), "coin": coin, "group": group, "venue": v, "fee": fname, **r})
    if not rows:
        return None
    df = pl.DataFrame(rows)
    b = df.filter(pl.col("fee") == "base").group_by("venue", "lat").agg(pl.len(), (pl.col("gross_bp") - pl.col("fee_bp")).mean())
    print(d, coin, group, " ".join(f"{r[0]}/{r[1]}:{r[2]}/{r[3]:+.1f}" for r in b.sort("venue", "lat").filter(pl.col("lat").is_in([0, 10, 50])).iter_rows()), flush=True)
    return df


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    xt.contract_sizes()
    tasks = []
    for d in xt.DAYS:
        tasks += [(d, c, "rule") for c in xt.select(d)] + [(d, c, "control") for c in xt.CONTROL]
    with ThreadPoolExecutor(max_workers=int(os.environ.get("XL_WORKERS", 6))) as pool:
        for i, df in enumerate(pool.map(lambda t: job(*t), tasks)):
            if df is not None:
                df.write_parquet(OUT / f"tr_{TS}_{i:04d}.parquet")


def report() -> None:
    d = pl.read_parquet(OUT / f"tr_{TS}_*.parquet").with_columns((pl.col("gross_bp") - pl.col("fee_bp")).alias("net_bp"),
                                                                 ((pl.col("gross_bp") - pl.col("fee_bp")) / 1e4 * pl.col("usd")).alias("net_usd"))
    days = d["day"].n_unique()
    md = ["# 연구 ① 지연별 수익성 v1", "", __doc__ or "", "", f"표본 {days}일, 규칙 코인 {d.filter(pl.col('group') == 'rule')['coin'].n_unique()}종, 시각 기준 {TS}", ""]
    for fee in FEES:
        md += [f"## 수수료 {fee}", "", "| 코인군 | 거래소 | " + " | ".join(f"{L}ms" for L in LATS) + " |", "|---|---|" + "---|" * len(LATS)]
        x = d.filter(pl.col("fee") == fee)
        for (g, v), part in sorted(x.group_by("group", "venue"), key=lambda kv: kv[0]):
            cells = []
            for L in LATS:
                p = part.filter(pl.col("lat") == L)
                if p.height == 0:
                    cells.append("–"); continue
                daily = p.group_by("day").agg(pl.col("net_usd").sum())["net_usd"]
                cells.append(f"{p['net_bp'].mean():+.1f}bp · ${daily.sum() / days:+,.0f}/일")
            md.append(f"| {'규칙' if g == 'rule' else '비교군'} | {v} | " + " | ".join(cells) + " |")
        md.append("")
    Path(f"results/xex_latency_{TS}_v1.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    report() if "--report" in sys.argv else main()
