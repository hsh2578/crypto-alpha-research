"""30일 변동성: std_30(ret). 숏 팩터(저변동 롱)."""
import polars as pl

from factors._roll import out, roll

SIGN, WINDOW = -1, 30


def compute(df: pl.DataFrame) -> pl.DataFrame:
    return out(df, roll(pl.col("ret"), WINDOW, "std"))
