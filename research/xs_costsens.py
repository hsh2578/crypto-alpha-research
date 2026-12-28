"""시장중립 북(저변동+펀딩, 7요일 분할) 비용 민감도: 편도 0.08%(기본)·0.15%·0.25%·0.50%."""
import polars as pl
from backtest.xs_book import load, simulate, stats
pp, sigs = load()
btc = pp.filter(pl.col("symbol") == "BTCUSDT").select("date", pl.col("r_next").alias("btc"))
out = []
for c in (0.0015, 0.0025, 0.005):
    runs = [simulate(sigs["저변동+펀딩"], pp, cost=c, wd=w).select("date", pl.col("r").alias(f"r{w}"), pl.col("cost").alias(f"c{w}"), pl.col("gross").alias(f"g{w}")) for w in range(7)]
    df = runs[0]
    for x in runs[1:]:
        df = df.join(x, on="date")
    o = df.select("date", pl.mean_horizontal([f"r{w}" for w in range(7)]).alias("r"), pl.mean_horizontal([f"c{w}" for w in range(7)]).alias("cost"), pl.mean_horizontal([f"g{w}" for w in range(7)]).alias("gross"))
    st = stats(o, btc)
    line = f"편도 {c:.2%}: " + " | ".join(st[:3]) + " | " + st[-1]
    out.append(line); print(line, flush=True)
open("results/xs_costsens.md", "w", encoding="utf-8").write("\n".join(out))
