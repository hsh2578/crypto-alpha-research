"""Amihud 비유동성: mean_30(|ret| / quote_volume). 롱 팩터(비유동 프리미엄)."""
import polars as pl

from factors._roll import out, roll

SIGN, WINDOW = 1, 30


def compute(df: pl.DataFrame) -> pl.DataFrame:
    return out(df, roll(pl.col("ret").abs() / pl.col("quote_volume"), WINDOW, "mean"))
