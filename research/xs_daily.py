"""후보 1·2: 시장중립 북 매일 리밸런싱 / 1주 반전 크로스섹션 (2026-12-29, 팀 판정 방식).

엔진: backtest/xs_real.simulate 그대로(베타 중립·1/변동성·15% 상한·변동성 타깃·+30% 숏 손절·실제 펀딩·드리프트).
  주 1회 = 7요일 분할(tranche), 매일 = wd=None 단일 북.
비용(리밸런싱 주문 편도, 명목 대비): 팀 가정 강화학습 2.85 / 지정가 3.0 / 시장가 7.1bp + 알트 현실 10bp(정액),
  그리고 우리 현실 엔진(시장가: 테이커+스프레드+충격 / 지정가 5분→시장가). 손절·상폐 청산은 항상 시장가.

사전 판정 기준(결과 보기 전 고정):
  설계 2021-04~2023-12, 시험 2024-01~2026-11. 후보 3개(이 파일 2 + settle_1h 1) → 본페로니 기준 t ≥ 2.4.
  후보 1 통과 = 시험 기간 매일 북의 강화학습 비용 후 t ≥ 2.4 이고 같은 비용에서 주 1회 북보다 연율이 높음.
    부가 판정 '체결이 전략 선택을 바꾼다' = 강화학습·지정가 비용에선 매일 > 주 1회, 시장가 7.1bp 에선 매일 < 주 1회.
  후보 2 통과 = 시험 기간 강화학습 비용 후 t ≥ 2.4, 설계 기간도 양수. 신호 = 1주 수익률 역순(ret_1w, 부호 반전), 매일 리밸런싱.
실행: python -m research.xs_daily → results/xs_daily_v1.md
"""
from __future__ import annotations

import math
from datetime import date
from pathlib import Path

import polars as pl

import factors
from backtest import xs_real
from backtest.xs_book import load
from factors import _xs
from research import ic

FLAT = {"강화학습 2.85bp": 2.85e-4, "지정가 3.0bp": 3.0e-4, "시장가 7.1bp": 7.1e-4, "알트 현실 10bp": 10e-4}
REAL = ["현실 시장가", "현실 지정가"]
PER = [("설계 2021-04~23", date(2021, 4, 1), date(2023, 12, 31)), ("시험 2024~26", date(2024, 1, 1), date(2026, 12, 31))]
_ORIG = xs_real.order_cost


def set_cost(name: str) -> None:
    if name in FLAT:
        c = FLAT[name]
        xs_real.order_cost = lambda r, q, c=c: c
    else:
        xs_real.order_cost, xs_real.EXEC = _ORIG, ("taker" if name == "현실 시장가" else "limit")


def run(sc, pp, daily: bool) -> pl.DataFrame:
    if daily:
        return xs_real.simulate(sc, pp, 1e5, None).select("date", "r", "cost")
    return xs_real.tranche(sc, pp, 1e5).select("date", "r", "cost")


def row(df: pl.DataFrame, a: date, b: date) -> dict:
    x = df.filter(pl.col("date").is_between(a, b))
    p = ic.perf(x["r"])
    yrs = x.height / 365
    return {"ann": p["ann"], "sh": p["sharpe"], "t": p["sharpe"] * math.sqrt(yrs), "mdd": p["mdd"], "cost": x["cost"].mean() * 365}


def main() -> None:
    pp, sigs = load()
    uni = pp.select("date", "symbol", "uni")
    rev = _xs.standardize(factors.compute_all(pp, ["ret_1w"])["ret_1w"], uni, -1)
    cases = [("후보1 저변동+펀딩 주 1회(7요일 분할)", sigs["저변동+펀딩"], False),
             ("후보1 저변동+펀딩 매일", sigs["저변동+펀딩"], True),
             ("후보2 1주 반전 매일", rev, True)]
    md = ["# 후보 1·2 — 매일 리밸런싱 / 1주 반전 (팀 판정 방식)", "", "자본 $10만, 연율(복리)·샤프·t(=샤프×√년)·MDD·연 비용. 판정 기준은 research/xs_daily.py docstring.", ""]
    for lab, sc, daily in cases:
        md += [f"## {lab}", "", "| 비용 | " + " | ".join(f"{p[0]} 연율 / 샤프 / t / MDD / 연비용" for p in PER) + " |", "|---|---|---|"]
        for cn in list(FLAT) + REAL:
            set_cost(cn)
            df = run(sc, pp, daily)
            cells = []
            for _, a, b in PER:
                s = row(df, a, b)
                cells.append(f"{s['ann']:+.1%} / {s['sh']:.2f} / {s['t']:.1f} / {s['mdd']:.0%} / {s['cost']:.1%}")
            md.append(f"| {cn} | " + " | ".join(cells) + " |")
            print(lab, cn, cells, flush=True)
        md.append("")
    set_cost("현실 시장가")
    Path("results/xs_daily_v1.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
