"""과적합 점검·해결 — (1) 워크포워드 재설계 (2) 미사용 구간 홀드아웃 (3) 디플레이티드 샤프.
(1) 매년 1/1 에 그 전 데이터(2020-07 ~ 전년 말, 확장 창)만으로 다시 고른다:
    팩터: M2 9개 + 당일 펀딩, 일별 Rank IC(대상 = 다음날 가격수익 − 펀딩)의 NW t |t|>2 & |평균|>0.01 → 선택, 부호는 IC 부호.
    합성: 선택 팩터 점수 동일가중(유효 절반 이상).  손절: {20%, 30%, 50%, 없음} 중 학습 구간 샤프 최대(월요일 트랜치 1개로 평가).
    그해는 그 선택으로만 운용 → 2022~2026 표본 외 수익을 이어 붙임(현실 비용 엔진, $10만, 7요일 분할).
(2) 홀드아웃: 설계 때 쓰지 않은 2020-07 ~ 2021-03 에 현재 고정 설계(저변동 3개 + 펀딩 30%, 손절 30%) 적용.
(3) 디플레이티드 샤프: 이 계열에서 시도한 설정 수 N 과 시도 샤프들의 분산으로 '최대 샤프 기대치'를 구하고,
    최종 샤프가 그보다 클 확률(PSR 대비 기준치 = 기대 최대 샤프).
실행: python -m research.wf → results/wf_v1.md"""
from __future__ import annotations

import math
import os
from datetime import date
from pathlib import Path
from statistics import NormalDist

import polars as pl

import factors
from backtest import xs_real as xr
from backtest.xs_book import load, stats
from factors import _xs
from research import ic

TRAIN0 = date(2020, 7, 1)
STOPS = [0.2, 0.3, 0.5, None]
YEARS = [2022, 2023, 2024, 2025, 2026]


def factor_scores(pp: pl.DataFrame) -> dict[str, pl.DataFrame]:
    uni = pp.select("date", "symbol", "uni")
    raw = factors.compute_all(pp)
    sc = {n: _xs.standardize(f, uni, factors.REGISTRY[n][1]) for n, f in raw.items()}
    sc["funding"] = _xs.standardize(pp.select("date", "symbol", pl.col("funding_sum").alias("value")), uni, -1)
    return sc


def deflated_sharpe(r: pl.Series, n_trials: int, trial_sr_ann: list[float]) -> dict:
    """Bailey & López de Prado(2014). 일 수익률 기준 SR, 시도 샤프 분산은 연율 → 일 단위로 환산."""
    T = r.len()
    sr = r.mean() / r.std()
    m = r.mean(); s = r.std()
    skew = ((r - m) ** 3).mean() / s ** 3
    kurt = ((r - m) ** 4).mean() / s ** 4
    v = pl.Series([x / math.sqrt(365) for x in trial_sr_ann]).var()
    g = 0.5772156649
    z = NormalDist().inv_cdf
    sr0 = math.sqrt(v) * ((1 - g) * z(1 - 1 / n_trials) + g * z(1 - 1 / (n_trials * math.e)))
    den = math.sqrt((1 - skew * sr + (kurt - 1) / 4 * sr ** 2) / (T - 1))
    return {"sr_ann": sr * math.sqrt(365), "sr0_ann": sr0 * math.sqrt(365), "dsr": NormalDist().cdf((sr - sr0) / den),
            "psr0": NormalDist().cdf(sr / den), "skew": skew, "kurt": kurt, "T": T}


def main() -> None:
    import sys
    from datetime import timedelta
    rolling = "--rolling" in sys.argv          # 학습 창: 확장(기본) | 직전 2년 고정(롤링)
    # 결합 방식(B1, 11/27): ew 동일가중(기존) | icw 학습 IC 크기 비례 | topK 학습 NW t 상위 K개 동일가중
    combine = os.environ.get("XS_COMBINE", "ew")
    tag = ("rolling" if rolling else "expanding") + f"_{xr.EXEC}" + ("" if combine == "ew" else f"_{combine}")
    pp, sigs = load()
    btc = pp.filter(pl.col("symbol") == "BTCUSDT").select("date", pl.col("r_next").alias("btc"))
    sc = factor_scores(pp)
    target = pp.with_columns((pl.col("r_next") - pl.col("f_next")).alias("fwd_1"))
    ics = {n: ic.rank_ic(s, target, 1) for n, s in sc.items()}
    md = [f"# 과적합 점검·해결 v1 ({tag})", "", __doc__ or "", "", f"## (1) 워크포워드 선택 내역 — 학습 창 {'직전 2년 롤링' if rolling else '확장'}", "",
          "| 시험 연도 | 선택 팩터(부호) | 손절 | 학습 샤프(손절별) |", "|---|---|---|---|"]
    pieces, sched = [], {}
    for Y in YEARS:
        cut = date(Y, 1, 1)
        t0 = max(TRAIN0, cut - timedelta(days=730)) if rolling else TRAIN0
        chosen = []
        for n, x in ics.items():
            t = x.filter((pl.col("date") >= t0) & (pl.col("date") < cut))
            sm = ic.ic_summary(t, 1)
            if sm["mean"] is not None and sm["nw_t"] is not None and abs(sm["nw_t"]) > 2 and abs(sm["mean"]) > 0.01:
                chosen.append((n, 1 if sm["mean"] > 0 else -1, sm["mean"], abs(sm["nw_t"])))
        if combine.startswith("top"):
            chosen = sorted(chosen, key=lambda c: -c[3])[:int(combine[3:])]
        wts = {n: (abs(m) if combine == "icw" else 1.0) for n, _, m, _ in chosen}
        wbar = sum(wts.values()) / len(wts)
        comp = _xs.composite({n: sc[n].with_columns(pl.col("score") * sg * wts[n] / wbar) for n, sg, _, _ in chosen}).select("date", "symbol", "score")
        tr = {}
        for sl in STOPS:
            s = xr.simulate(comp, pp, 1e5 / 7, 0, start=t0, end=cut, stop_sched={y: sl for y in range(2020, 2027)})
            tr[sl] = ic.perf(s["r"])["sharpe"] or -9
        best = max(tr, key=tr.get)
        sched[Y] = best
        pieces.append(comp.filter(pl.col("date").dt.year() == Y))
        md.append(f"| {Y} | " + ", ".join(f"{n}({'+' if sg > 0 else '−'}{abs(m):.3f})" for n, sg, m, _ in chosen) +
                  f" | {best if best is None else f'{best:.0%}'} | " + ", ".join(f"{k if k is None else f'{k:.0%}'}:{v:.2f}" for k, v in tr.items()) + " |")
        print(md[-1], flush=True)
    wf_sig = pl.concat(pieces)
    wf = xr.tranche(wf_sig, pp, 1e5, start=date(2022, 1, 1), stop_sched=sched)
    fixed = xr.tranche(sigs["저변동+펀딩"], pp, 1e5, start=date(2022, 1, 1))
    md += ["", "## (1) 결과: 2022-01 ~ 2026-11 표본 외(워크포워드) vs 현재 고정 설계(같은 구간)", ""]
    for nm, s in (("워크포워드", wf), ("고정 설계", fixed)):
        st = stats(s, btc)
        md += [f"### {nm}", ""] + [f"- {l}" for l in st if not l.startswith(("전체", "선택", "2021"))] + [""]
        p = ic.perf(s["r"])
        md.append(f"- 2022~ 전체: {p['ann']:+.1%} / {p['sharpe']:.2f} / {p['mdd']:+.1%}")
        md.append("")
        print(nm, p, flush=True)
    wf.write_parquet(f"results/wf_oos_{tag}.parquet")
    if rolling:
        Path(f"results/wf_{tag}_v1.md").write_text("\n".join(md), encoding="utf-8")
        print("\n".join(md))
        return

    # (2) 홀드아웃
    ho = xr.tranche(sigs["저변동+펀딩"], pp, 1e5, start=date(2020, 7, 1), end=date(2021, 4, 1))
    p = ic.perf(ho["r"])
    md += ["## (2) 홀드아웃 2020-07 ~ 2021-03 (현재 고정 설계, 설계 때 미사용)", "",
           f"- {p['ann']:+.1%} / 샤프 {p['sharpe']:.2f} / MDD {p['mdd']:+.1%}, {ho.height}일, 평균 노출 {ho['gross'].mean():.2f}", ""]
    print("holdout", p, flush=True)

    # (3) 디플레이티드 샤프 — 이 계열에서 실제로 돌린 설정들의 연 샤프(results/xs_*.md 에서 옮김)
    trials = [-0.02, -0.16, 0.16, 0.54, 0.55, 0.80, 0.89, 0.02, -0.11, 0.22, 0.60, 0.62, 0.89, 1.04,      # xs_book ①~⑦
              0.27, -0.37, 0.62, 0.78, 0.82, 1.06, 0.64, 0.33, -0.34, 0.60, 0.92, 0.03, 0.88, 0.81,      # xs_robust
              0.87, 0.81, 0.96, 0.89, 1.03, 1.13, 0.83, 1.04, 0.63, 0.70, 0.89, 0.69, 0.20,              # stopfill·tranche·costsens
              1.04, 0.96, 0.68, 0.63, 0.98, 0.87, 1.05]                                                    # xs_real·sens2
    final = pl.read_parquet("results/xs_real_저변동+펀딩_100000.parquet")["r"]
    ds = deflated_sharpe(final, len(trials), trials)
    md += ["## (3) 디플레이티드 샤프 (최종 설계, 2021-04 ~ 2026-11)", "",
           f"- 시도 설정 수 N = {len(trials)}, 시도 샤프 표준편차 {pl.Series(trials).std():.2f}",
           f"- 관측 샤프 {ds['sr_ann']:.2f}, 운으로 기대되는 최대 샤프 {ds['sr0_ann']:.2f}",
           f"- 디플레이티드 샤프(진짜 샤프 > 기대 최대 샤프일 확률) {ds['dsr']:.1%}, 단순 PSR(샤프>0 확률) {ds['psr0']:.1%}",
           f"- 일수익 왜도 {ds['skew']:.2f}, 첨도 {ds['kurt']:.1f}, 일수 {ds['T']}", ""]
    print(md[-5:], flush=True)
    Path(f"results/wf_{tag}_v1.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
