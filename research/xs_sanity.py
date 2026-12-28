"""시장중립 북 결과 검증 — 현실 비용 엔진, 자본 $10만, 7요일 분할.
기본 / 신호 1일 지연 / 신호 반전 / 무작위 신호(시드 2개). 손익 분해: 연 펀딩 수입·연 비용·연 가격 손익."""
import numpy as np
import polars as pl
from backtest.xs_book import load, stats
from backtest.xs_real import tranche

pp, sigs = load()
btc = pp.filter(pl.col("symbol") == "BTCUSDT").select("date", pl.col("r_next").alias("btc"))
base = sigs["저변동+펀딩"]
cases = [("기본", base),
         ("신호 1일 지연", base.with_columns(pl.col("date") + pl.duration(days=1))),
         ("신호 반전", base.with_columns(-pl.col("score")))]
for seed in (1, 2):
    rng = np.random.default_rng(seed)
    cases.append((f"무작위 신호 #{seed}", base.with_columns(pl.Series("score", rng.random(base.height)))))
out = ["| 검증 | 전체 | 선택 ≤2023 | 검증 ≥2024 | 연 펀딩 | 연 비용 | 연 가격 손익 |", "|---|---|---|---|---|---|---|"]
for nm, sc in cases:
    o = tranche(sc, pp, 1e5)
    st = stats(o, btc)
    f, c = o["fund"].mean() * 365, o["cost"].mean() * 365
    price = o["r"].mean() * 365 - f + c
    line = f"| {nm} | {st[0].split(': ')[1]} | {st[1].split(': ')[1]} | {st[2].split(': ')[1]} | {f:+.1%} | {-c:+.1%} | {price:+.1%} |"
    out.append(line); print(line, flush=True)
open("results/xs_sanity.md", "w", encoding="utf-8").write("# 시장중립 북 검증\n\n" + __doc__ + "\n\n" + "\n".join(out))
