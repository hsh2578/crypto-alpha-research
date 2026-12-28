"""리뷰 권고 민감도(현실 비용 엔진, $10만, 7요일 분할): 수정 후 기본 / 반쪽 스프레드 5bp / 10bp / 레버리지 상한 1배."""
import polars as pl
import backtest.xs_real as xr
from backtest.xs_book import load, stats

pp, sigs = load()
btc = pp.filter(pl.col("symbol") == "BTCUSDT").select("date", pl.col("r_next").alias("btc"))
out = ["| 변형 | 전체 | 선택 ≤2023 | 검증 ≥2024 | 기타 |", "|---|---|---|---|---|"]
for nm, hs, lev in (("수정 후 기본", 0.0002, 2.0), ("반쪽 스프레드 5bp", 0.0005, 2.0), ("반쪽 스프레드 10bp", 0.001, 2.0), ("레버리지 상한 1배", 0.0002, 1.0)):
    xr.HS, xr.LEV_MAX = hs, lev
    st = stats(xr.tranche(sigs["저변동+펀딩"], pp, 1e5), btc)
    line = f"| {nm} | " + " | ".join(x.split(": ")[1] for x in st[:3]) + f" | {st[-1]} |"
    out.append(line); print(line, flush=True)
open("results/xs_sens2.md", "w", encoding="utf-8").write("\n".join(out))
