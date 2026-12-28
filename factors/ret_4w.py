"""4주 모멘텀: Σ logret[t−27, t]. 롱 팩터."""
import polars as pl

from factors._roll import out, roll

SIGN, WINDOW = 1, 28


def compute(df: pl.DataFrame) -> pl.DataFrame:
    return out(df, roll(pl.col("logret"), WINDOW, "sum"))
