"""숏 손절 체결가를 1분봉으로 재현 → xs_book 재계산.
이벤트(종목, 날짜 d, 손절가 L)마다 d+1 일 1분봉에서 고가 ≥ L 인 첫 분을 찾는다.
  중간 체결 = max(L, 그 분 종가) × 1.001,  보수 체결 = 그 분 고가 × 1.001.  1분봉 없으면 L × 1.05(보수 가정).
실행: python -m research.xs_stopfill → results/xs_stopfill.md"""
from datetime import timedelta
from pathlib import Path

import polars as pl

from backtest.xs_book import load, simulate, stats

ROOT = Path("D:/crypto-data/raw/um_klines_1m")


def fills(events):
    mid, hi, slip_mid, slip_hi, miss = {}, {}, [], [], 0
    for s, d, L in set(events):
        day = d + timedelta(days=1)
        f = ROOT / f"symbol={s}" / f"year={day.year}" / f"month={day.month:02d}.parquet"
        if not f.exists():
            miss += 1
            continue
        x = (pl.read_parquet(f, columns=["ts", "high", "close"])
               .with_columns(pl.from_epoch("ts", time_unit="ms").dt.date().alias("dd")).filter(pl.col("dd") == day).sort("ts"))
        hit = x.filter(pl.col("high") >= L)
        if hit.height == 0:
            miss += 1
            continue
        c, h = hit["close"][0], hit["high"][0]
        mid[(s, d)] = max(L, c) * 1.001
        hi[(s, d)] = h * 1.001
        slip_mid.append(mid[(s, d)] / L - 1)
        slip_hi.append(hi[(s, d)] / L - 1)
    return mid, hi, pl.Series(slip_mid), pl.Series(slip_hi), miss


pp, sigs = load()
btc = pp.filter(pl.col("symbol") == "BTCUSDT").select("date", pl.col("r_next").alias("btc"))
md = ["# 손절 체결 1분봉 재현", "", __doc__, ""]
for sig in ("저변동+펀딩", "펀딩만"):
    ev = []
    simulate(sigs[sig], pp, events=ev)
    mid, hi, sm, sh, miss = fills(ev)
    md += [f"## {sig}", "", f"손절 이벤트 {len(set(ev))}건 (주당 약 {len(set(ev)) / 290:.1f}건), 1분봉 없음/미발견 {miss}건",
           f"체결 슬리피지(손절가 대비) 중간: 평균 {sm.mean():.2%}, 중앙 {sm.median():.2%}, 90% {sm.quantile(0.9):.2%}, 최대 {sm.max():.1%}",
           f"체결 슬리피지 보수(분 고가): 평균 {sh.mean():.2%}, 중앙 {sh.median():.2%}, 90% {sh.quantile(0.9):.2%}, 최대 {sh.max():.1%}", ""]
    for nm, fd in (("중간 체결", mid), ("보수 체결(분 고가)", hi)):
        st = stats(simulate(sigs[sig], pp, stop_fill=fd, stop_slip=0.05), btc)
        md += [f"### {nm} (1분봉 없는 건은 5%)", ""] + [f"- {l}" for l in st] + [""]
        print(sig, nm, st[0], st[1], st[2], flush=True)
Path("results/xs_stopfill.md").write_text("\n".join(md), encoding="utf-8")
print("\n".join(md))
