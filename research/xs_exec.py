"""시장중립 북 — 리밸런싱 집행 방식 비교(고정 설계, $10만, 7요일 분할, 2021-04 ~).
taker = 기존(시장가). limit = 최우선 지정가 5분 → 미체결분 시장가(backtest/xs_real.order_cost, 근거 results/ob_exec_v1.md).
체결률 민감도 0.9(기본)·0.8·0.7. 손절·상폐 청산은 모두 시장가.
실행: python -m research.xs_exec → results/xs_exec_v1.md"""
from __future__ import annotations

from pathlib import Path

import polars as pl

from backtest import xs_real as xr
from backtest.xs_book import load, stats
from research import ic


def main() -> None:
    pp, sigs = load()
    btc = pp.filter(pl.col("symbol") == "BTCUSDT").select("date", pl.col("r_next").alias("btc"))
    md = ["# 시장중립 북 — 집행 방식 비교 v1", "", __doc__ or "", "",
          "| 집행 | 체결률 | 연율 | 샤프 | MDD | 연 비용 |", "|---|---|---|---|---|---|"]
    detail = []
    for mode, fill in (("taker", None), ("limit", 0.9), ("limit", 0.8), ("limit", 0.7)):
        xr.EXEC, xr.FILL = mode, fill or xr.FILL
        out = xr.tranche(sigs["저변동+펀딩"], pp, 1e5)
        p = ic.perf(out["r"])
        md.append(f"| {mode} | {fill or '-'} | {p['ann']:+.1%} | {p['sharpe']:.2f} | {p['mdd']:+.1%} | {out['cost'].mean() * 365:.2%} |")
        detail += [f"### {mode} {fill or ''}", ""] + [f"- {l}" for l in stats(out, btc)] + [""]
        print(md[-1], flush=True)
    Path("results/xs_exec_v1.md").write_text("\n".join(md + [""] + detail), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
