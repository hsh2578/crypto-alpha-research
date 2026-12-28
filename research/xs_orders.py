"""시장중립 북(저변동+펀딩, 주 1회 7요일 분할, 자본 $10만)의 실제 주문 목록 → 강화학습 체결 비용을 붙일 입력.
주문 = 리밸런싱 비중 변화 1건(종목·방향·금액) + 숏 손절. 상폐 청산은 제외(드묾). 비용 엔진은 현실 시장가(금액 경로만 영향).
열: date wd symbol kind side(+1 매수/−1 매도) usd w_old w_new vol(연) adv(30일 평균 거래대금) depth1(1% 호가 깊이 USD)
    ret_d(주문 당일 수익률) close + part(usd/adv) urgent(주문 방향과 당일 가격 방향이 같음 = 쫓아가는 주문)
실행: python -m research.xs_orders [자본] → results/xs_orders.parquet, results/xs_orders_v1.md"""
from __future__ import annotations

import sys
from pathlib import Path

import polars as pl

from backtest import xs_real
from backtest.xs_book import load


def main(capital: float = 1e5) -> None:
    pp, sigs = load()
    log: list = []
    for wd in range(7):
        xs_real.simulate(sigs["저변동+펀딩"], pp, capital / 7, wd, orders=log)
    o = (pl.DataFrame(log, infer_schema_length=None)
           .with_columns((pl.col("usd") / pl.col("adv")).alias("part"),
                         ((pl.col("side") * pl.col("ret_d")) > 0).alias("urgent"),
                         pl.col("symbol").is_in(["BTCUSDT", "ETHUSDT"]).alias("major")))
    o.write_parquet("results/xs_orders.parquet")
    yrs = (o["date"].max() - o["date"].min()).days / 365
    q = lambda c, p: o[c].quantile(p)
    md = [f"# 시장중립 북 실제 주문 목록 (자본 ${capital:,.0f}, 2021-04~2026-11)", "",
          f"- 주문 {o.height:,}건(연 {o.height / yrs:,.0f}건), 종목 {o['symbol'].n_unique()}개, 리밸런싱 {o.filter(pl.col('kind') == 'rebal').height:,} / 손절 {o.filter(pl.col('kind') == 'stop').height:,}",
          f"- 주문 금액: 중앙 ${q('usd', .5):,.0f} · 10% ${q('usd', .1):,.0f} · 90% ${q('usd', .9):,.0f} · 최대 ${o['usd'].max():,.0f}",
          f"- $1만 미만 비중 {(o['usd'] < 1e4).mean():.1%}, $1천 미만 {(o['usd'] < 1e3).mean():.1%}",
          f"- 거래대금 대비 주문(참여율): 중앙 {q('part', .5):.5%} · 90% {q('part', .9):.4%}",
          f"- 1% 호가 깊이 대비 주문: 중앙 {(o['usd'] / o['depth1']).quantile(.5):.2%} · 90% {(o['usd'] / o['depth1']).quantile(.9):.2%} (깊이 있는 주문 {o['depth1'].is_not_null().mean():.0%})",
          f"- 종목 연변동성: 중앙 {q('vol', .5):.0%} · 90% {q('vol', .9):.0%}",
          f"- BTC·ETH 주문 비중 {o['major'].mean():.1%}",
          f"- 쫓아가는 주문(매수인데 그날 상승 / 매도인데 하락) {o['urgent'].mean():.1%}", "",
          "## 연도별", "", "| 연도 | 주문 수 | 중앙 금액 | 90% 금액 | 중앙 변동성 |", "|---|---|---|---|---|"]
    for g in o.with_columns(pl.col("date").dt.year().alias("y")).partition_by("y", maintain_order=True):
        md.append(f"| {g['y'][0]} | {g.height:,} | ${g['usd'].median():,.0f} | ${g['usd'].quantile(.9):,.0f} | {g['vol'].median():.0%} |")
    md += ["", "## 자주 거래한 종목 상위 15", "", "| 종목 | 주문 수 | 중앙 금액 | 중앙 변동성 |", "|---|---|---|---|"]
    top = o.group_by("symbol").agg(pl.len().alias("n"), pl.col("usd").median().alias("m"), pl.col("vol").median().alias("v")).sort("n", descending=True).head(15)
    md += [f"| {r['symbol']} | {r['n']} | ${r['m']:,.0f} | {r['v']:.0%} |" for r in top.iter_rows(named=True)]
    Path("results/xs_orders_v1.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 1e5)
