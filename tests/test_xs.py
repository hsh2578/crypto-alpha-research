"""factors/_xs.py — 전처리(prep)·표준화(standardize)·합성(composite). 명세 research/preprocessing.md §2~§5."""
from datetime import date, timedelta

import polars as pl
import pytest

from factors import _xs

D0 = date(2024, 1, 1)


def _panel(rows: list[dict]) -> pl.DataFrame:
    """rows: {symbol, day(int), close, [open, high, low, qv, listed, uni, mcap]}. 빠진 날은 캔들 없음."""
    base = {"open": None, "high": None, "low": None, "qv": 1e6, "listed": True, "uni": True, "mcap": 1e9}
    out = []
    for r in rows:
        r = {**base, **r}
        c = r["close"]
        out.append({"date": D0 + timedelta(r["day"]), "symbol": r["symbol"],
                    "open": r["open"] if r["open"] is not None else c,
                    "high": r["high"] if r["high"] is not None else c, "low": r["low"] if r["low"] is not None else c,
                    "close": c, "quote_volume": r["qv"], "mcap_usd": r["mcap"], "mcap_source": "coingecko",
                    "in_top50": r["uni"], "in_top100": True, "listed": r["listed"]})
    return pl.DataFrame(out)


def _cfg(**kw) -> dict:
    return {**_xs.DEFAULT, "corporate_actions": [], **kw}


def test_prep_drops_unlisted_and_zero_volume():
    p = _panel([{"symbol": "A", "day": i, "close": 1.0} for i in range(3)]
               + [{"symbol": "A", "day": 3, "close": 1.0, "listed": False},
                  {"symbol": "A", "day": 4, "close": 1.0, "qv": 0.0}])
    out = _xs.prep(p, _cfg())
    assert out.height == 3 and out["date"].max() == D0 + timedelta(2)


def test_prep_ret_uses_previous_valid_close_across_gap():
    p = _panel([{"symbol": "A", "day": 0, "close": 100.0}, {"symbol": "A", "day": 2, "close": 110.0}])
    out = _xs.prep(p, _cfg())
    r = out.filter(pl.col("date") == D0 + timedelta(2))["ret"][0]
    assert r == pytest.approx(0.10)


def test_prep_fwd_alignment():
    """t 종가 신호 → t+1 시가 체결 → t+h 종가. fwd_h = close[t+h] / open[t+1] − 1."""
    p = _panel([{"symbol": "A", "day": 0, "close": 100.0},
                {"symbol": "A", "day": 1, "open": 100.0, "close": 105.0},
                {"symbol": "A", "day": 2, "open": 105.0, "close": 120.0}])
    out = _xs.prep(p, _cfg(horizons=[1, 2])).sort("date")
    assert out["fwd_1"][0] == pytest.approx(0.05) and out["fwd_2"][0] == pytest.approx(0.20)
    assert out["fwd_1"][2] is None and out["fwd_2"][1] is None


def test_prep_outliers():
    rows = [{"symbol": "A", "day": 0, "close": 1.0}, {"symbol": "A", "day": 1, "close": 12.0},   # +1100% → null
            {"symbol": "B", "day": 0, "close": 1.0}, {"symbol": "B", "day": 1, "close": 4.5},    # +350% 뒤 반락: 실제 스퀴즈 → 유지
            {"symbol": "B", "day": 2, "close": 1.0}, {"symbol": "B", "day": 3, "close": 1.2},    # (Open Crypto 300% 규칙은 쓰지 않음)
            {"symbol": "BNXUSDT", "day": 0, "close": 100.0}, {"symbol": "BNXUSDT", "day": 1, "close": 1.0}]
    ca = [{"symbol": "BNXUSDT", "date": D0 + timedelta(1), "factor": 0.01}]
    out = _xs.prep(_panel(rows), _cfg(corporate_actions=ca))

    def ret(sym, day):
        return out.filter((pl.col("symbol") == sym) & (pl.col("date") == D0 + timedelta(day)))["ret"][0]

    assert ret("A", 1) is None
    assert ret("B", 1) == pytest.approx(3.5) and ret("B", 2) == pytest.approx(1 / 4.5 - 1) and ret("B", 3) == pytest.approx(0.2)
    assert ret("BNXUSDT", 1) is None


# ---------------------------------------------------------------- standardize / composite

def _f(vals: dict[str, float | None], day: int = 0) -> pl.DataFrame:
    return pl.DataFrame({"date": [D0 + timedelta(day)] * len(vals), "symbol": list(vals), "value": list(vals.values())})


def _uni(syms_in: list[str], syms_out: list[str], day: int = 0) -> pl.DataFrame:
    s = syms_in + syms_out
    return pl.DataFrame({"date": [D0 + timedelta(day)] * len(s), "symbol": s, "uni": [True] * len(syms_in) + [False] * len(syms_out)})


def test_standardize_universe_only():
    f = _f({"A": 1.0, "B": 2.0, "C": 3.0, "D": 4.0, "E": 5.0, "Z": 1e9})
    out = _xs.standardize(f, _uni(["A", "B", "C", "D", "E"], ["Z"]), sign=1).sort("symbol")
    assert out["symbol"].to_list() == ["A", "B", "C", "D", "E"]
    assert out["score"].to_list() == pytest.approx([-1 / 3, -1 / 6, 0.0, 1 / 6, 1 / 3])


def test_standardize_winsor_and_sign():
    vals = {f"S{i:03d}": float(i) for i in range(99)}
    vals["EXT"] = 1e9
    f = _f(vals)
    out = _xs.standardize(f, _uni(list(vals), []), sign=-1)
    ext = out.filter(pl.col("symbol") == "EXT")["score"][0]
    s98 = out.filter(pl.col("symbol") == "S098")["score"][0]
    assert ext == s98 == pytest.approx(-(99.5 / 101 - 0.5))   # 99% 경계로 깎여 S098 과 동점(평균 랭크 99.5) → 부호 반전으로 최저
    assert out["score"].abs().max() < 0.5 and out["score"].is_null().sum() == 0


def test_standardize_drops_null_values():
    f = _f({"A": 1.0, "B": None, "C": 3.0})
    out = _xs.standardize(f, _uni(["A", "B", "C"], []), sign=1)
    assert sorted(out["symbol"].to_list()) == ["A", "C"]


def test_composite_half_rule():
    s1 = _f({"A": 0.4, "B": -0.4}).rename({"value": "score"})
    s2 = _f({"A": 0.2}).rename({"value": "score"})
    s3 = _f({"A": 0.0}).rename({"value": "score"})
    out = _xs.composite({"f1": s1, "f2": s2, "f3": s3}).sort("symbol")
    a, b = out.filter(pl.col("symbol") == "A").row(0, named=True), out.filter(pl.col("symbol") == "B").row(0, named=True)
    assert a["score"] == pytest.approx(0.2) and a["n_valid"] == 3
    assert b["score"] is None and b["n_valid"] == 1      # 3개 중 1개 < ceil(3/2)=2 → null


# ---------------------------------------------------------------- 리뷰 지적(11/18): 전방수익률 정합성

def test_prep_fwd_null_across_calendar_gap():
    """행 기준 shift 가 아니라 달력 기준: t+1 캔들이 없으면 fwd_1 null, 사이에 공백이 있으면 fwd_h null."""
    p = _panel([{"symbol": "A", "day": 0, "close": 100.0}, {"symbol": "A", "day": 1, "close": 100.0},
                {"symbol": "A", "day": 4, "close": 200.0}, {"symbol": "A", "day": 5, "close": 200.0}])
    out = _xs.prep(p, _cfg(horizons=[1, 2])).sort("date")
    assert out["fwd_1"][0] == pytest.approx(0.0)       # 1/1 → 1/2 정상
    assert out["fwd_1"][1] is None and out["fwd_2"][1] is None   # 1/2 다음 캔들이 1/5
    assert out["fwd_2"][0] is None                      # 1/1 의 2일 뒤(1/3) 없음


def test_prep_fwd_null_through_bad_day():
    """(t, t+h] 안에 액면조정·이상치 날이 있으면 fwd_h null (preprocessing.md §3 강제 청산)."""
    rows = [{"symbol": "BNXUSDT", "day": i, "close": c} for i, c in enumerate([100.0, 100.0, 100.0, 1.0, 1.0, 1.0])]
    ca = [{"symbol": "BNXUSDT", "date": D0 + timedelta(3), "factor": 0.01}]
    out = _xs.prep(_panel(rows), _cfg(horizons=[1, 2], corporate_actions=ca)).sort("date")
    assert out["fwd_1"][1] == pytest.approx(0.0)       # 1/2 → 1/3 (조정 전)
    assert out["fwd_2"][1] is None                      # 1/2 → 1/4 가 조정일 포함
    assert out["fwd_1"][2] is None                      # 1/3 → 1/4 조정일
    assert out["fwd_1"][3] == pytest.approx(0.0)        # 조정 뒤는 정상
