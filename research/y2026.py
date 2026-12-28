"""2026 손실 원인 분해 — 고정 설계 신호(저변동+펀딩)로 매일 리밸런싱한 근사(비용·손절 제외).
(1) 월별 롱·숏 다리 기여(총수익 = 가격 − 펀딩), 시장(BTC, 상위 50 동일가중) (2) 2026 종목별 기여 상·하위
(3) 핵심 팩터 월별 Rank IC(대상 = 다음날 가격 − 펀딩): ivol_30d, max_ret_30d, spread_cs, funding
실행: python -m research.y2026 → results/y2026_v1.md"""
from __future__ import annotations

from collections import defaultdict
from datetime import date
from pathlib import Path

import polars as pl

from backtest.xs_book import build, load
from research import ic
from research.wf import factor_scores

START = date(2025, 1, 1)


def main() -> None:
    pp, sigs = load()
    sc = sigs["저변동+펀딩"]
    info = pp.filter(pl.col("date") >= START)
    by = {d: {r["symbol"]: r for r in g.iter_rows(named=True)} for (d,), g in info.group_by("date")}
    mon = defaultdict(lambda: defaultdict(float))
    sym = defaultdict(float)
    for d in sorted(by):
        w = build(sc, pp, d, True, True)
        if not w:
            continue
        m = d.strftime("%Y-%m")
        for s, v in w.items():
            r = by[d].get(s)
            if not r or r["r_next"] is None or not r["cont"]:
                continue
            x = v * (r["r_next"] - r["f_next"])
            mon[m]["long" if v > 0 else "short"] += x
            if d.year == 2026:
                sym[s] += x
    mkt = (info.filter(pl.col("uni")).group_by("date").agg(pl.col("r_next").mean().alias("ew")).join(
        info.filter(pl.col("symbol") == "BTCUSDT").select("date", pl.col("r_next").alias("btc")), on="date")
        .with_columns(pl.col("date").dt.strftime("%Y-%m").alias("m")).group_by("m").agg(pl.col("ew").sum(), pl.col("btc").sum()))
    mk = {r["m"]: r for r in mkt.iter_rows(named=True)}
    md = ["# 2026 손실 원인 분해", "", __doc__ or "", "", "## 월별 기여 (합산 수익, %)", "",
          "| 월 | 롱 다리 | 숏 다리 | 합계 | BTC | 알트 동일가중 |", "|---|---|---|---|---|---|"]
    for m in sorted(mon):
        L, S = mon[m]["long"], mon[m]["short"]
        md.append(f"| {m} | {L:+.1%} | {S:+.1%} | {L + S:+.1%} | {mk.get(m, {}).get('btc', 0):+.1%} | {mk.get(m, {}).get('ew', 0):+.1%} |")
    for y in ("2025", "2026"):
        L = sum(v["long"] for k, v in mon.items() if k.startswith(y)); S = sum(v["short"] for k, v in mon.items() if k.startswith(y))
        md.append(f"| **{y} 합** | {L:+.1%} | {S:+.1%} | {L + S:+.1%} | | |")
    srt = sorted(sym.items(), key=lambda kv: kv[1])
    md += ["", "## 2026 종목별 기여 (합산, %)", "", "손실 상위: " + ", ".join(f"{s} {v:+.1%}" for s, v in srt[:10]),
           "", "이익 상위: " + ", ".join(f"{s} {v:+.1%}" for s, v in srt[::-1][:10]), ""]
    fs = factor_scores(pp)
    target = pp.with_columns((pl.col("r_next") - pl.col("f_next")).alias("fwd_1"))
    md += ["## 핵심 팩터 월별 Rank IC (평균, 부호는 '롱 방향이 맞으면 +')", "", "| 월 | ivol_30d | max_ret_30d | spread_cs(−) | funding(−) |", "|---|---|---|---|---|"]
    ics = {}
    for n, sg in (("ivol_30d", 1), ("max_ret_30d", 1), ("spread_cs", -1), ("funding", 1)):
        x = ic.rank_ic(fs[n], target, 1).filter(pl.col("date") >= START)
        col = "ic"
        ics[n] = x.with_columns(pl.col("date").dt.strftime("%Y-%m").alias("m")).group_by("m").agg((pl.col(col) * sg).mean()).sort("m")
    months = ics["ivol_30d"]["m"].to_list()
    for m in months:
        md.append(f"| {m} | " + " | ".join(f"{ics[n].filter(pl.col('m') == m).row(0)[1]:+.3f}" for n in ics) + " |")
    for y in ("2025", "2026"):
        md.append(f"| **{y} 평균** | " + " | ".join(f"{ics[n].filter(pl.col('m').str.starts_with(y))[:, 1].mean():+.3f}" for n in ics) + " |")
    Path("results/y2026_v1.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
