"""팩터 예측력 측정 — Rank IC(스피어만), Newey-West t, 분위 수익률, 상위/하위 롱숏. 전부 polars.
입력: score [date,symbol,score] (factors._xs.standardize 출력), prepped (factors._xs.prep 출력, fwd_h·uni 열)."""
from __future__ import annotations

import math

import polars as pl


def _joined(score: pl.DataFrame, prepped: pl.DataFrame, h: int) -> pl.DataFrame:
    fwd = f"fwd_{h}"
    return (score.join(prepped.filter(pl.col("uni")).select("date", "symbol", fwd), on=["date", "symbol"], how="inner")
            .filter(pl.col("score").is_not_null() & pl.col(fwd).is_not_null())
            .rename({fwd: "fwd"}))


def rank_ic(score: pl.DataFrame, prepped: pl.DataFrame, h: int, min_n: int = 10) -> pl.DataFrame:
    """날짜별 스피어만 = 두 열을 그날 랭크한 뒤 피어슨. 유효 종목 < min_n → null."""
    j = _joined(score, prepped, h)
    return (j.group_by("date")
             .agg(pl.len().alias("n"), pl.corr(pl.col("score").rank(), pl.col("fwd").rank()).alias("ic"))
             .with_columns(pl.when(pl.col("n") >= min_n).then(pl.col("ic")).otherwise(None).alias("ic"))
             .sort("date"))


def ic_summary(ic: pl.DataFrame, lag: int) -> dict:
    """mean/std/IR/양수비율/n 과 Newey-West t(Bartlett 가중, lag L): var = γ0 + 2Σ(1−k/(L+1))γk, t = mean/√(var/n)."""
    x = ic["ic"].drop_nulls().drop_nans()   # pl.corr 는 상수 열에서 NaN
    n = x.len()
    if n < 3:
        return {"mean": None, "std": None, "ir": None, "pos_ratio": None, "nw_t": None, "n": n}
    m = x.mean()
    d = x - m
    g0 = (d * d).sum() / n
    var = g0
    for k in range(1, lag + 1):
        gk = (d.slice(k) * d.slice(0, n - k)).sum() / n
        var += 2 * (1 - k / (lag + 1)) * gk
    sd = x.std()
    return {"mean": m, "std": sd, "ir": m / sd if sd else None, "pos_ratio": (x > 0).mean(),
            "nw_t": m / math.sqrt(var / n) if var > 0 else None, "n": n}


def quantile_returns(score: pl.DataFrame, prepped: pl.DataFrame, h: int, q: int = 5) -> pl.DataFrame:
    """그날 유니버스 안 q 분위(1=최저 점수), 분위별 (fwd − 그날 평균 fwd) 평균."""
    j = _joined(score, prepped, h)
    j = j.with_columns((pl.col("fwd") - pl.col("fwd").mean().over("date")).alias("dm"),
                       ((pl.col("score").rank("ordinal").over("date") - 1) * q // pl.len().over("date") + 1).alias("q"))
    return j.group_by("q").agg(pl.col("dm").mean().alias("mean_fwd"), pl.len().alias("n")).sort("q")


def ls_returns(score: pl.DataFrame, prepped: pl.DataFrame, top: int, bottom: int, min_leg: int,
               cost: float) -> pl.DataFrame:
    """상위 top 롱 / 하위 bottom 숏, 다리별 동일가중(각 명목 1). t 점수 → fwd_1(t+1 시가→종가).
    turnover = Σ|w_t − w_{t−1}|, ret_net = ret_gross − turnover×cost. 다리 < min_leg → 그날 0."""
    # 다리는 t 시점 정보(점수)만으로 뽑는다. fwd 결측(t+1 거래 없음·상폐)은 t 에 모르는 정보라 제외하지 않고 수익 0 (마지막 종가 청산 근사)
    j = (score.join(prepped.filter(pl.col("uni")).select("date", "symbol", pl.col("fwd_1").alias("fwd")),
                    on=["date", "symbol"], how="inner")
         .filter(pl.col("score").is_not_null()).sort("date", "score"))
    j = j.with_columns(pl.col("score").rank("ordinal", descending=True).over("date").alias("rk_hi"),
                       pl.col("score").rank("ordinal").over("date").alias("rk_lo"))
    ok = (((pl.col("w") > 0).sum().over("date") >= min_leg) & ((pl.col("w") < 0).sum().over("date") >= min_leg))
    all_dates = j.select("date").unique().sort("date")
    w = (j.with_columns(pl.when(pl.col("rk_hi") <= top).then(1.0 / top)
                        .when(pl.col("rk_lo") <= bottom).then(-1.0 / bottom).otherwise(0.0).alias("w"))
          .with_columns(pl.when(ok).then(pl.col("w")).otherwise(0.0).alias("w"))
          .filter(pl.col("w") != 0).select("date", "symbol", "w", "fwd"))
    # 전일(직전 거래일) 가중치를 당일 날짜로 옮겨 붙인다
    dates = all_dates.with_columns(pl.col("date").shift(1).alias("prev"))   # 다리 미달로 비운 날도 거래일(청산·재진입 회전 반영)
    w_prev = (w.join(dates.select(pl.col("prev").alias("date"), pl.col("date").alias("cur")), on="date", how="inner")
                .select(pl.col("cur").alias("date"), "symbol", pl.col("w").alias("w_prev")))
    both = (w.join(w_prev, on=["date", "symbol"], how="full", coalesce=True)
              .with_columns(pl.col("w").fill_null(0.0), pl.col("w_prev").fill_null(0.0)))
    both = all_dates.join(both, on="date", how="left")   # 비운 날도 행 유지(수익 0)
    out = (both.group_by("date")
               .agg((pl.col("w") * pl.col("fwd").fill_null(0.0)).sum().alias("ret_gross"),
                    (pl.col("w").clip(lower_bound=0) * pl.col("fwd").fill_null(0.0)).sum().alias("ret_long"),
                    (pl.col("w").clip(upper_bound=0) * pl.col("fwd").fill_null(0.0)).sum().alias("ret_short"),
                    (pl.col("w") - pl.col("w_prev")).abs().sum().alias("turnover"),
                    (pl.col("w") > 0).sum().alias("n_long"), (pl.col("w") < 0).sum().alias("n_short"))
               .sort("date"))
    return out.with_columns((pl.col("ret_gross") - pl.col("turnover") * cost).alias("ret_net"))


def perf(ret: pl.Series) -> dict:
    """일 수익률 → 연율(복리, 365일), 샤프(√365, 참고용), MDD."""
    r = ret.fill_null(0.0)
    n = r.len()
    eq = (1 + r).cum_prod()
    ann = eq[-1] ** (365 / n) - 1 if n else None
    sd = r.std()
    return {"ann": ann, "sharpe": r.mean() / sd * math.sqrt(365) if sd else None,
            "mdd": (eq / eq.cum_max() - 1).min(), "n": n}


def factor_corr(scores: dict[str, pl.DataFrame]) -> pl.DataFrame:
    """팩터 점수 간 스피어만(날짜별 랭크 상관의 평균). 행 = factor, 열 = 팩터 이름."""
    names = list(scores)
    df = None
    for n in names:
        s = scores[n].select("date", "symbol", pl.col("score").alias(n))
        df = s if df is None else df.join(s, on=["date", "symbol"], how="inner")
    rows = []
    for a in names:
        row = {"factor": a}
        for b in names:
            c = (df.group_by("date").agg(pl.corr(pl.col(a).rank(), pl.col(b).rank()).alias("c"))
                   .filter(pl.col("c").is_not_null() & pl.col("c").is_not_nan())["c"].mean())  # 1종목 날은 NaN
            row[b] = c
        rows.append(row)
    return pl.DataFrame(rows)
