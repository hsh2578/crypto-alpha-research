"""xs_book 강건성 — 손절 체결·수준, 리밸런싱 요일, 종목 수 (테이커 비용)."""
import polars as pl
from backtest.xs_book import load, simulate, stats

pp, sigs = load()
btc = pp.filter(pl.col("symbol") == "BTCUSDT").select("date", pl.col("r_next").alias("btc"))
cases = [("기본", {}), ("손절 슬리피지 5%", {"stop_slip": 0.05}), ("손절 슬리피지 10%", {"stop_slip": 0.10}),
         ("손절 20%", {"stop_lvl": 0.20}), ("손절 50%", {"stop_lvl": 0.50}), ("목요일 리밸런싱", {"wd": 3}),
         ("금요일 리밸런싱", {"wd": 4}), ("종목 15개", {"n": 15})]
out = []
for sig in ("저변동+펀딩", "펀딩만"):
    for nm, kw in cases:
        st = stats(simulate(sigs[sig], pp, **kw), btc)
        line = f"| {sig} | {nm} | " + " | ".join(st[i] for i in (0, 1, 2)) + f" | {st[-1]} |"
        out.append(line); print(line, flush=True)
open("results/xs_robust.md", "w", encoding="utf-8").write("| 신호 | 변형 | 전체 | 선택 ≤2023 | 검증 ≥2024 | 기타 |\n|---|---|---|---|---|---|\n" + "\n".join(out))
