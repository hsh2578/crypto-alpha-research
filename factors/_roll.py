"""팩터 공통 롤링 헬퍼. 윈도 N, 유효 관측 ≥ ceil(0.8N) 일 때만 값."""
from __future__ import annotations

import polars as pl

from factors._xs import min_obs


def roll(expr: pl.Expr, window: int, how: str) -> pl.Expr:
    fn = getattr(expr, f"rolling_{how}")
    return fn(window_size=window, min_samples=min_obs(window)).over("symbol")


def out(df: pl.DataFrame, value: pl.Expr) -> pl.DataFrame:
    return df.sort("symbol", "date").select("date", "symbol", value.alias("value"))
