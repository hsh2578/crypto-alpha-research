"""호가 집행 v2 — (1) 틱 크기(가격 대비)별 지정가 절감 (2) 사건마다 집행 방식을 고르는 모형이 '항상 LMT300'을 이기나.
입력: results/ob_exec_events.parquet (research.ob_exec, 비용 = 도착 중간가 대비 bp + 수수료).
틱 크기 bp ≈ 종목·일별 최소 스프레드(1틱)의 중앙값.
모형: 방식별 비용(MKT, LMT30, LMT60, LMT300)을 피처로 선형 회귀(numpy 최소제곱) → 예측 비용이 가장 작은 방식 선택.
  피처: 틱 bp, 스프레드 bp, log(주문 / 최우선 잔량), 내 방향 불균형(imb × side), log 주문 $, 소형 그룹 여부 + 주요 교차항.
검증: 2023-09 학습 → 2024-03 시험, 반대 방향도. 기준 = 항상 LMT300. 차이 t 는 창(종목·일·시각) 단위 평균으로(같은 창의 사건끼리 상관).
상한: 사후에 방식별 실제 비용 최소를 고르는 오라클(달성 불가, 여지 크기 확인용).
실행: python -m research.ob_policy → results/ob_policy_v1.md"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import polars as pl

STRATS = ["MKT", "LMT30", "LMT60", "LMT300"]


def features(d: pl.DataFrame) -> np.ndarray:
    tk = d["tick_bp"].to_numpy(); sp = d["spread_bp"].to_numpy()
    rel = np.log(d["usd"].to_numpy() / np.maximum(d["best_usd"].to_numpy(), 1.0))
    im = (d["imb"] * d["side"]).to_numpy(); lu = np.log(d["usd"].to_numpy())
    sm = (d["grp"] == "숏(소형)").cast(pl.Float64).to_numpy()
    return np.column_stack([np.ones(len(d)), tk, sp, rel, im, lu, sm, tk * rel, im * rel, sp * rel, np.maximum(rel, 0)])


def pick(train: pl.DataFrame, test: pl.DataFrame) -> np.ndarray:
    Xtr, Xte = features(train), features(test)
    pred = np.column_stack([Xte @ np.linalg.lstsq(Xtr, train[s].to_numpy(), rcond=None)[0] for s in STRATS])
    return test.select(STRATS).to_numpy()[np.arange(test.height), pred.argmin(1)], pred.argmin(1)


def tstat(d: pl.DataFrame, diff: np.ndarray) -> float:
    g = d.with_columns(pl.Series("x", diff)).group_by("sym", "day", "h").agg(pl.col("x").mean())["x"]
    return g.mean() / (g.std() / math.sqrt(g.len()))


def main() -> None:
    ev = pl.read_parquet("results/ob_exec_events.parquet").with_columns(pl.col("day").str.slice(0, 7).alias("mon"))
    tick = ev.group_by("sym", "day").agg(pl.col("spread_bp").min()).group_by("sym").agg(pl.col("spread_bp").median().alias("tick_bp"))
    ev = ev.join(tick, on="sym")
    md = ["# 호가 집행 v2 — 틱 크기·집행 선택 모형", "", __doc__ or "", ""]

    # (1) 틱 크기별
    q = ev["tick_bp"].quantile(1 / 3), ev["tick_bp"].quantile(2 / 3)
    ev = ev.with_columns(pl.when(pl.col("tick_bp") <= q[0]).then(pl.lit("1 작음")).when(pl.col("tick_bp") <= q[1]).then(pl.lit("2 중간"))
                         .otherwise(pl.lit("3 큼")).alias("tbin"))
    md += ["## (1) 가격 대비 틱 크기별 (종목 3분위)", "", "| 틱 구간 | 틱 bp 범위 | 종목 | 주문 $ | MKT | LMT300 | 절감 | 5분 체결률 |", "|---|---|---|---|---|---|---|---|"]
    for r in (ev.group_by("tbin", "usd").agg(pl.col("tick_bp").min().alias("lo"), pl.col("tick_bp").max().alias("hi"), pl.col("sym").n_unique().alias("n"),
                                             pl.col("MKT").mean(), pl.col("LMT300").mean(), pl.col("fill300").mean()).sort("tbin", "usd").iter_rows(named=True)):
        md.append(f"| {r['tbin']} | {r['lo']:.2f}~{r['hi']:.2f} | {r['n']} | {r['usd']:,} | {r['MKT']:.2f} | {r['LMT300']:.2f} | {r['LMT300'] - r['MKT']:+.2f} | {r['fill300']:.0%} |")
    md += ["", "종목별 틱 bp: " + ", ".join(f"{s.removesuffix('USDT')} {t:.2f}" for s, t in tick.sort("tick_bp").iter_rows()), ""]

    # (2) 선택 모형
    md += ["## (2) 집행 선택 모형 — 표본 외 (bp, 낮을수록 좋음)", "",
           "| 학습 → 시험 | 주문 $ | 항상 MKT | 항상 LMT300 | 모형 | 모형 − LMT300 | t(창 단위) | 오라클 | 모형 선택 비율 MKT/30/60/300 |", "|---|---|---|---|---|---|---|---|---|"]
    for a, b in (("2023-09", "2024-03"), ("2024-03", "2023-09")):
        tr, te = ev.filter(pl.col("mon") == a), ev.filter(pl.col("mon") == b)
        cost, ch = pick(tr, te)
        te = te.with_columns(pl.Series("model", cost), pl.Series("ch", ch), pl.Series("oracle", te.select(STRATS).to_numpy().min(1)))
        for usd in [None, 2_000, 10_000, 50_000]:
            x = te if usd is None else te.filter(pl.col("usd") == usd)
            diff = (x["model"] - x["LMT300"]).to_numpy()
            share = "/".join(f"{(x['ch'] == k).mean():.0%}" for k in range(4))
            md.append(f"| {a} → {b} | {'전체' if usd is None else f'{usd:,}'} | {x['MKT'].mean():.2f} | {x['LMT300'].mean():.2f} | {x['model'].mean():.2f} | "
                      f"{diff.mean():+.2f} | {tstat(x, diff):+.1f} | {x['oracle'].mean():.2f} | {share} |")
    Path("results/ob_policy_v1.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
