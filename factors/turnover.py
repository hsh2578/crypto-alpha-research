"""회전율: mean_30(quote_volume) / mcap. 숏 팩터."""
import polars as pl

from factors._roll import out, roll

SIGN, WINDOW = -1, 30


def compute(df: pl.DataFrame) -> pl.DataFrame:
    return out(df, roll(pl.col("quote_volume"), WINDOW, "mean") / pl.when(pl.col("mcap_usd") > 0).then(pl.col("mcap_usd")))
