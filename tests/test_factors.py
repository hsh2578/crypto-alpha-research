"""factors/*.py — 팩터 1개 = 파일 1개, compute(prepped) -> [date,symbol,value], SIGN. look-ahead 금지."""
import math
import random
from datetime import date, timedelta

import polars as pl
import pytest

import factors
from factors import _xs

D0 = date(2024, 1, 1)


def _prepped(n_days: int = 120, symbols=("A", "B"), seed: int = 0) -> pl.DataFrame:
    rng = random.Random(seed)
    rows = []
    for s in symbols:
        c = 100.0
        for i in range(n_days):
            o = c
            c = c * math.exp(rng.gauss(0, 0.03))
            hi, lo = max(o, c) * (1 + abs(rng.gauss(0, 0.01))), min(o, c) * (1 - abs(rng.gauss(0, 0.01)))
            rows.append({"date": D0 + timedelta(i), "symbol": s, "open": o, "high": hi, "low": lo, "close": c,
                         "quote_volume": 1e6 * (1 + rng.random()), "mcap_usd": 1e9 * (1 + rng.random()),
                         "mcap_source": "coingecko", "in_top50": True, "in_top100": True, "listed": True})
    return _xs.prep(pl.DataFrame(rows), {**_xs.DEFAULT, "corporate_actions": []})


def test_ret_1w_is_sum_of_7_logrets_and_null_before():
    df = _prepped(n_days=10, symbols=("A",))
    out = factors.REGISTRY["ret_1w"][0](df).sort("date")
    lr = df.sort("date")["logret"].to_list()          # lr[0] 은 null
    assert out["value"][5] is None                    # 유효 관측 5(lr[1..5]) < ceil(7×0.8)=6
    assert out["value"][6] == pytest.approx(sum(lr[1:7]))  # 6개 유효 → 값
    assert out["value"][9] == pytest.approx(sum(lr[3:10]))


def test_ret_12w_ex1w_skips_last_week():
    df = _prepped(n_days=100, symbols=("A",))
    out = factors.REGISTRY["ret_12w_ex1w"][0](df).sort("date")
    lr = df.sort("date")["logret"].to_list()
    t = 99
    assert out["value"][t] == pytest.approx(sum(lr[t - 83:t - 6]))   # [t−83, t−7]


def test_no_lookahead():
    df = _prepped(n_days=120)
    cut = D0 + timedelta(100)
    df2 = df.with_columns([pl.when(pl.col("date") > cut).then(pl.col(c) * 3.0).otherwise(pl.col(c)).alias(c)
                           for c in ("open", "high", "low", "close", "quote_volume", "mcap_usd")])
    df2 = df2.with_columns(pl.when(pl.col("date") > cut).then(pl.col("ret") + 1.0).otherwise(pl.col("ret")).alias("ret"),
                           pl.when(pl.col("date") > cut).then(pl.col("logret") + 1.0).otherwise(pl.col("logret")).alias("logret"))
    for name, (fn, _) in factors.REGISTRY.items():
        a = fn(df).filter(pl.col("date") <= cut).sort("symbol", "date")["value"]
        b = fn(df2).filter(pl.col("date") <= cut).sort("symbol", "date")["value"]
        assert a.equals(b), name


def test_spread_cs_nonnegative_and_zero_for_constant_range():
    df = _prepped(n_days=60, symbols=("A",))
    out = factors.REGISTRY["spread_cs"][0](df)
    assert out["value"].drop_nulls().min() >= 0
    flat = df.with_columns(pl.col("close").alias("high"), pl.col("close").alias("low"))
    assert factors.REGISTRY["spread_cs"][0](flat)["value"].drop_nulls().abs().max() == pytest.approx(0.0)


def test_registry_signs_and_price_only():
    signs = {n: s for n, (_, s) in factors.REGISTRY.items()}
    assert signs == {"ret_1w": 1, "ret_4w": 1, "ret_12w_ex1w": 1, "log_mcap": -1, "turnover": -1, "amihud": 1,
                     "ivol_30d": -1, "max_ret_30d": -1, "spread_cs": 1}
    assert set(factors.PRICE_ONLY) == {"ret_1w", "ret_4w", "ret_12w_ex1w", "ivol_30d", "max_ret_30d", "spread_cs"}


def test_compute_all_returns_every_factor_with_standard_columns():
    df = _prepped(n_days=40)
    out = factors.compute_all(df)
    assert set(out) == set(factors.REGISTRY)
    for v in out.values():
        assert v.columns == ["date", "symbol", "value"] and v.height == df.height
