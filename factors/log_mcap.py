"""사이즈: ln(시총). 숏 팩터(소형 롱). mcap_source='proxy'(close×OI) 구간은 보고서에서 분리."""
import polars as pl

from factors._roll import out

SIGN = -1


def compute(df: pl.DataFrame) -> pl.DataFrame:
    return out(df, pl.when(pl.col("mcap_usd") > 0).then(pl.col("mcap_usd").log()))
