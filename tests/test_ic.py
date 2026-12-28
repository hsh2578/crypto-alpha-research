"""research/ic.py — Rank IC(스피어만), Newey-West t, 분위 수익률, 상위/하위 롱숏."""
import math
import random
from datetime import date, timedelta

import polars as pl
import pytest

from research import ic

D0 = date(2024, 1, 1)


def _day(day: int, vals: dict[str, float], fwd: dict[str, float]) -> tuple[pl.DataFrame, pl.DataFrame]:
    d = D0 + timedelta(day)
    score = pl.DataFrame({"date": [d] * len(vals), "symbol": list(vals), "score": list(vals.values())})
    prepped = pl.DataFrame({"date": [d] * len(fwd), "symbol": list(fwd), "fwd_1": list(fwd.values()),
                            "uni": [True] * len(fwd)})
    return score, prepped


def test_rank_ic_perfect_inverse_and_min_n():
    syms = [f"S{i}" for i in range(10)]
    sc, pr = _day(0, {s: float(i) for i, s in enumerate(syms)}, {s: float(i) ** 2 for i, s in enumerate(syms)})
    assert ic.rank_ic(sc, pr, 1)["ic"][0] == pytest.approx(1.0)
    sc2 = sc.with_columns(-pl.col("score"))
    assert ic.rank_ic(sc2, pr, 1)["ic"][0] == pytest.approx(-1.0)
    assert ic.rank_ic(sc.head(9), pr, 1)["ic"][0] is None          # 종목 9 < 10 → null


def test_nw_t_lag0_equals_plain_t():
    rng = random.Random(1)
    x = [rng.gauss(0.02, 0.1) for _ in range(300)]
    s = pl.DataFrame({"date": [D0 + timedelta(i) for i in range(300)], "ic": x})
    m = sum(x) / len(x)
    sd = math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1))
    out = ic.ic_summary(s, lag=0)
    assert out["mean"] == pytest.approx(m) and out["n"] == 300
    assert out["nw_t"] == pytest.approx(m / (sd / math.sqrt(300)), rel=1e-2)   # 모분산 vs 표본분산 차이 허용
    assert out["pos_ratio"] == pytest.approx(sum(v > 0 for v in x) / 300)


def test_nw_t_lag_shrinks_for_autocorrelated_series():
    x = [math.sin(i / 10) + 0.3 for i in range(400)]       # 강한 양의 자기상관
    s = pl.DataFrame({"date": [D0 + timedelta(i) for i in range(400)], "ic": x})
    assert abs(ic.ic_summary(s, lag=10)["nw_t"]) < abs(ic.ic_summary(s, lag=0)["nw_t"])


def test_quantile_returns_demeaned_sum_zero():
    syms = [f"S{i}" for i in range(20)]
    sc, pr = _day(0, {s: float(i) for i, s in enumerate(syms)}, {s: 0.01 * i for i, s in enumerate(syms)})
    out = ic.quantile_returns(sc, pr, 1, q=5).sort("q")
    assert out["q"].to_list() == [1, 2, 3, 4, 5]
    assert out["mean_fwd"].sum() == pytest.approx(0.0, abs=1e-12)
    assert out["mean_fwd"][4] > out["mean_fwd"][0]


def test_ls_turnover_cost_and_min_leg():
    # 1일: 롱 {E,D} 숏 {A,B}. 2일: D→C 교체 → 롱 다리 비중 0.5 가 바뀜 → turnover 0.5(한쪽 다리 명목 1 기준 합 1.0)
    s1 = {"A": 1.0, "B": 2.0, "C": 3.0, "D": 4.0, "E": 5.0}
    s2 = {"A": 1.0, "B": 2.0, "C": 5.0, "D": 3.0, "E": 6.0}
    f = {"A": -0.02, "B": -0.01, "C": 0.0, "D": 0.01, "E": 0.02}
    sc = pl.concat([_day(0, s1, f)[0], _day(1, s2, f)[0]])
    pr = pl.concat([_day(0, s1, f)[1], _day(1, s2, f)[1]])
    out = ic.ls_returns(sc, pr, top=2, bottom=2, min_leg=2, cost=0.001).sort("date")
    assert out["ret_gross"][0] == pytest.approx((0.01 + 0.02) / 2 - (-0.02 - 0.01) / 2)
    assert out["turnover"][0] == pytest.approx(2.0)          # 첫날 전부 신규: 롱 1 + 숏 1
    assert out["turnover"][1] == pytest.approx(1.0)          # D(0.5) 매도 + C(0.5) 매수
    assert out["ret_net"][1] == pytest.approx(out["ret_gross"][1] - 1.0 * 0.001)
    assert out["ret_long"][0] == pytest.approx((0.01 + 0.02) / 2) and out["ret_short"][0] == pytest.approx(-(-0.02 - 0.01) / 2)
    small = ic.ls_returns(sc, pr, top=2, bottom=2, min_leg=3, cost=0.001)
    assert small["ret_gross"].abs().sum() == 0 and small["turnover"].sum() == 0


def test_perf_annualizes_daily_returns():
    r = pl.Series([0.001] * 365)
    p = ic.perf(r)
    assert p["ann"] == pytest.approx(1.001 ** 365 - 1) and p["mdd"] == pytest.approx(0.0)
    r2 = pl.Series([0.1, -0.5, 0.2])
    assert ic.perf(r2)["mdd"] == pytest.approx(-0.5)


def test_factor_corr_is_spearman_by_day_averaged():
    syms = [f"S{i}" for i in range(10)]
    a = _day(0, {s: float(i) for i, s in enumerate(syms)}, {})[0]
    b = a.with_columns((pl.col("score") ** 3).alias("score"))
    c = a.with_columns((-pl.col("score")).alias("score"))
    one = _day(1, {"S0": 1.0}, {})[0]          # 종목 1개인 날 → 그날 상관 NaN, 평균에서 제외
    a, b, c = (pl.concat([x, one]) for x in (a, b, c))
    m = ic.factor_corr({"a": a, "b": b, "c": c})
    assert m.filter(pl.col("factor") == "a")["b"][0] == pytest.approx(1.0)
    assert m.filter(pl.col("factor") == "a")["c"][0] == pytest.approx(-1.0)


# ---------------------------------------------------------------- 리뷰 지적(11/18)

def test_ls_ranks_on_score_only_null_fwd_counts_as_zero():
    """t 시점에 모르는 t+1 결측(상폐·거래 없음)으로 종목을 빼면 미래 정보. 점수만으로 다리를 뽑고 결측 fwd 는 0."""
    s = {"A": 1.0, "B": 2.0, "C": 3.0, "D": 4.0, "E": 5.0}
    sc, pr = _day(0, s, {"A": -0.01, "B": -0.01, "C": 0.02, "D": 0.01, "E": None})
    out = ic.ls_returns(sc, pr, top=2, bottom=2, min_leg=2, cost=0.0)
    assert out["n_long"][0] == 2 and out["ret_gross"][0] == pytest.approx(0.01 / 2 + 0.01)  # E(0)+D 롱, C 는 다리 밖


def test_ls_flat_day_charges_exit_and_reentry_turnover():
    s = {"A": 1.0, "B": 2.0, "C": 3.0, "D": 4.0, "E": 5.0}
    f = {k: 0.0 for k in s}
    sc = pl.concat([_day(0, s, f)[0], _day(1, {"A": 1.0, "B": 2.0}, {})[0], _day(2, s, f)[0]])
    pr = pl.concat([_day(0, s, f)[1], _day(1, {"A": 1.0, "B": 2.0}, {"A": 0.0, "B": 0.0})[1], _day(2, s, f)[1]])
    out = ic.ls_returns(sc, pr, top=2, bottom=2, min_leg=2, cost=0.0).sort("date")
    assert out["turnover"].to_list() == pytest.approx([2.0, 2.0, 2.0])   # 진입 / 전량 청산 / 재진입
    assert out["n_long"][1] == 0


def test_ic_summary_drops_nan_days():
    s = pl.DataFrame({"date": [D0 + timedelta(i) for i in range(5)], "ic": [0.1, 0.2, float("nan"), 0.3, None]})
    out = ic.ic_summary(s, lag=0)
    assert out["n"] == 3 and out["mean"] == pytest.approx(0.2)
