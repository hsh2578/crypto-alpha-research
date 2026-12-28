"""MAX 효과: max_30(ret). 숏 팩터(복권형 수요)."""
import polars as pl

from factors._roll import out, roll

SIGN, WINDOW = -1, 30


def compute(df: pl.DataFrame) -> pl.DataFrame:
    return out(df, roll(pl.col("ret"), WINDOW, "max"))
