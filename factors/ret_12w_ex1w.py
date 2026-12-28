"""12주 모멘텀(최근 1주 제외): Σ logret[t−83, t−7] = 84일 합 − 7일 합. 롱 팩터."""
import polars as pl

from factors._roll import out, roll

SIGN, WINDOW, SKIP = 1, 84, 7


def compute(df: pl.DataFrame) -> pl.DataFrame:
    return out(df, roll(pl.col("logret"), WINDOW, "sum") - roll(pl.col("logret"), SKIP, "sum"))
