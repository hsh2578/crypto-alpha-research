"""Corwin-Schultz(2012) 고저 스프레드 추정, 30일 평균. 롱 팩터(비유동 프리미엄, E1).
β = Σ_{t−1,t} ln(H/L)², γ = ln(max(H_t,H_{t−1}) / min(L_t,L_{t−1}))²,
α = (√(2β) − √β)/(3 − 2√2) − √(γ/(3 − 2√2)), S = 2(e^α − 1)/(1 + e^α), 음수 → 0."""
import math

import polars as pl

from factors._roll import out, roll

SIGN, WINDOW = 1, 30
_K = 3 - 2 * math.sqrt(2)


def compute(df: pl.DataFrame) -> pl.DataFrame:
    df = df.sort("symbol", "date")
    hl2 = (pl.col("high") / pl.col("low")).log().pow(2)
    beta = hl2 + hl2.shift(1).over("symbol")
    gamma = (pl.max_horizontal(pl.col("high"), pl.col("high").shift(1).over("symbol"))
             / pl.min_horizontal(pl.col("low"), pl.col("low").shift(1).over("symbol"))).log().pow(2)
    alpha = ((2 * beta).sqrt() - beta.sqrt()) / _K - (gamma / _K).sqrt()
    s = (2 * (alpha.exp() - 1) / (1 + alpha.exp())).clip(lower_bound=0.0)
    return out(df.with_columns(s.alias("_cs")), roll(pl.col("_cs"), WINDOW, "mean"))
