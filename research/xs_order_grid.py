"""주문 목록(results/xs_orders.parquet)을 변동성 × 금액 칸으로 나눈 표 — 강화학습 체결 비용을 붙일 칸.
최소 주문 기준: 리밸런싱 변화 < $100 은 실제 운용에서 건너뛴다고 보고 제외(손절은 모두 유지).
ponytail: 건너뛴 주문이 이후 비중·손익에 주는 영향은 재시뮬레이션하지 않음(금액 비중 작음, 아래에 표시).
실행: python -m research.xs_order_grid → results/xs_order_grid_v1.md, results/xs_order_grid.csv"""
from pathlib import Path

import polars as pl

MIN_USD = 100
VOL = [(0, .8, "낮음 <80%"), (.8, 1.5, "중간 80~150%"), (1.5, 99, "높음 ≥150%")]
SIZE = [(0, 250, "<$250"), (250, 1000, "$250~1천"), (1000, 3000, "$1천~3천"), (3000, 1e9, "≥$3천")]


def label(col, bins):
    e = pl.lit(None, dtype=pl.Utf8)
    for lo, hi, name in reversed(bins):
        e = pl.when((pl.col(col) >= lo) & (pl.col(col) < hi)).then(pl.lit(name)).otherwise(e)
    return e


o = pl.read_parquet("results/xs_orders.parquet")
yrs = (o["date"].max() - o["date"].min()).days / 365
small = o.filter((pl.col("kind") == "rebal") & (pl.col("usd") < MIN_USD))
k = o.filter(~((pl.col("kind") == "rebal") & (pl.col("usd") < MIN_USD))).with_columns(
    label("vol", VOL).alias("vb"), label("usd", SIZE).alias("sb"))
g = (k.group_by("vb", "sb").agg(pl.len().alias("n"), pl.col("usd").sum().alias("usd"), pl.col("urgent").mean().alias("urg"),
                                pl.col("major").mean().alias("maj"), pl.col("vol").median().alias("vmed"))
       .with_columns((pl.col("n") / yrs).alias("n_yr"), (pl.col("usd") / pl.col("usd").sum()).alias("usd_sh")))
g.sort("vb", "sb").write_csv("results/xs_order_grid.csv")
md = [f"# 주문 칸 나누기 (변동성 × 금액), 최소 주문 ${MIN_USD}", "",
      f"- 제외한 소액 리밸런싱 {small.height:,}건({small.height / o.height:.0%}), 금액 비중 {small['usd'].sum() / o['usd'].sum():.1%}",
      f"- 남은 주문 {k.height:,}건(연 {k.height / yrs:,.0f}건), 연 거래금액 ${k['usd'].sum() / yrs:,.0f} (자본 $10만의 {k['usd'].sum() / yrs / 1e5:.0f}배)", "",
      "칸 값 = 연 주문 수 / 거래금액 비중", "", "| 변동성 \\ 금액 | " + " | ".join(s[2] for s in SIZE) + " | 합계 |", "|---" * (len(SIZE) + 2) + "|"]
for _, _, vn in VOL:
    cells = []
    for _, _, sn in SIZE:
        r = g.filter((pl.col("vb") == vn) & (pl.col("sb") == sn))
        cells.append(f"{r['n_yr'][0]:,.0f} / {r['usd_sh'][0]:.0%}" if r.height else "–")
    t = g.filter(pl.col("vb") == vn)
    md.append(f"| {vn} | " + " | ".join(cells) + f" | {t['n_yr'].sum():,.0f} / {t['usd_sh'].sum():.0%} |")
cells = []
for _, _, sn in SIZE:
    t = g.filter(pl.col("sb") == sn)
    cells.append(f"{t['n_yr'].sum():,.0f} / {t['usd_sh'].sum():.0%}")
md += [f"| 합계 | " + " | ".join(cells) + f" | {g['n_yr'].sum():,.0f} / 100% |", "",
       "## 변동성 구간별 특성", "", "| 변동성 | 중앙 변동성 | BTC·ETH 비중 | 쫓아가는 주문 비중 |", "|---|---|---|---|"]
for _, _, vn in VOL:
    t = k.filter(pl.col("vb") == vn)
    md.append(f"| {vn} | {t['vol'].median():.0%} | {t['major'].mean():.0%} | {t['urgent'].mean():.0%} |")
Path("results/xs_order_grid_v1.md").write_text("\n".join(md), encoding="utf-8")
print("\n".join(md))
