"""저변동+펀딩 북(주 1회, 7요일 분할)에 체결 방법별 '실측' 비용을 붙인다 (2026-12-29).

비용: 하이퍼리퀴드 L3 2026-07 모의체결(선물 다리만, 수수료 메이커 1.5/테이커 4.5bp, 지연 500ms 기본)의
  알트 5종(XRP·NEAR·WLD·ZEC·PUMP) 평균 왕복 비용을 주문 금액별로 잰 표(size_perp_*.csv)에서,
  리밸런싱 주문 1건의 편도 비용 = 왕복/2, 금액 사이는 선형 보간(범위 밖은 끝값).
방법: 시장가(A) / 지정가 240초 후 시장가(B) / 단순 규칙(C) / 강화학습(R). 손절·상폐 청산은 엔진 그대로.
실행: python -m research.rl_book <size_perp.csv> [지연ms] → results/rl_book_v1.md
"""
from __future__ import annotations

import math
import sys
from datetime import date
from pathlib import Path

import numpy as np
import polars as pl

from backtest import xs_real
from backtest.xs_book import load
from research import ic

NAME = {"A": "시장가", "B": "지정가(240초 뒤 시장가)", "C": "단순 규칙", "R": "강화학습"}
PER = [("전체 2021-04~2026-11", date(2021, 4, 1), date(2026, 12, 31)),
       ("설계 2021-04~23", date(2021, 4, 1), date(2023, 12, 31)),
       ("시험 2024~26", date(2024, 1, 1), date(2026, 12, 31))]


def curve(csv: str, lat: int) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    d = pl.read_csv(csv).filter(pl.col("latency") == lat)
    g = d.group_by("policy", "usd").agg(pl.col("roundtrip_bp").mean()).sort("usd")
    return {p: (g.filter(pl.col("policy") == p)["usd"].to_numpy(), g.filter(pl.col("policy") == p)["roundtrip_bp"].to_numpy())
            for p in NAME}


def main() -> None:
    csv, lat = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 500
    cv = curve(csv, lat)
    pp, sigs = load()
    md = ["# 체결 방법별 북 성과 — 실측 체결 비용 적용", "",
          f"주 1회 7요일 분할 저변동+펀딩 북, 자본 $10만. 비용표 `{Path(csv).name}`, 지연 {lat}ms, 알트 5종 평균, 편도=왕복/2.", "",
          "## 주문 금액별 편도 비용(bp)", "", "| 금액 | " + " | ".join(NAME.values()) + " |", "|---|" + "---|" * 4]
    for u in cv["A"][0]:
        md.append(f"| ${u:,.0f} | " + " | ".join(f"{np.interp(u, *cv[p]) / 2:.2f}" for p in NAME) + " |")
    md += ["", "## 북 성과", "", "| 방법 | " + " | ".join(f"{p[0]} 연율 / 샤프 / t / 연비용" for p in PER) + " |", "|---|---|---|---|"]
    res = {}
    for p, nm in NAME.items():
        x, y = cv[p]
        xs_real.order_cost = lambda r, q, x=x, y=y: float(np.interp(q, x, y)) / 2 * 1e-4
        df = xs_real.tranche(sigs["저변동+펀딩"], pp, 1e5).select("date", "r", "cost")
        cells = []
        for lab, a, b in PER:
            s = df.filter(pl.col("date").is_between(a, b))
            q = ic.perf(s["r"])
            t = q["sharpe"] * math.sqrt(s.height / 365)
            res[(p, lab)] = q["ann"]
            cells.append(f"{q['ann']:+.1%} / {q['sharpe']:.2f} / {t:.1f} / {s['cost'].mean() * 365:.2%}")
        md.append(f"| {nm} | " + " | ".join(cells) + " |")
        print(nm, cells, flush=True)
    md += ["", "## 강화학습의 연 수익률 개선(%p)", "", "| 비교 | " + " | ".join(p[0] for p in PER) + " |", "|---|---|---|---|"]
    for p in "ABC":
        md.append(f"| 강화학습 − {NAME[p]} | " + " | ".join(f"{(res[('R', l)] - res[(p, l)]) * 100:+.2f}" for l, _, _ in PER) + " |")
    Path(f"results/rl_book_{lat}_v1.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
