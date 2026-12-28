"""요일 분할 운용: 자본 7등분, 각 트랜치가 다른 요일에 리밸런싱 → 일 수익률 평균. 리밸런싱 요일 운 제거.
손절 체결은 기본 1% 슬리피지(1분봉 재현 결과 중앙 0.1~0.5%, 90% 분위 1~2%), 비용 테이커/지정가."""
from pathlib import Path

import polars as pl

from backtest.xs_book import load, simulate, stats

pp, sigs = load()
btc = pp.filter(pl.col("symbol") == "BTCUSDT").select("date", pl.col("r_next").alias("btc"))
md = ["# 요일 분할 운용(7 트랜치)", "", __doc__, ""]
for sig in ("저변동+펀딩", "펀딩만", "저변동만"):
    for mode, c in (("테이커", 0.0008), ("지정가", 0.0003)):
        runs = [simulate(sigs[sig], pp, cost=c, wd=w).select("date", pl.col("r").alias(f"r{w}"), pl.col("cost").alias(f"c{w}"), pl.col("gross").alias(f"g{w}")) for w in range(7)]
        df = runs[0]
        for x in runs[1:]:
            df = df.join(x, on="date", how="inner")
        out = df.select("date", pl.mean_horizontal([f"r{w}" for w in range(7)]).alias("r"),
                        pl.mean_horizontal([f"c{w}" for w in range(7)]).alias("cost"), pl.mean_horizontal([f"g{w}" for w in range(7)]).alias("gross"))
        out.write_parquet(f"results/xs_tranche_{sig}_{mode}.parquet")
        st = stats(out, btc)
        per = [stats(r.rename({f"r{w}": "r", f"c{w}": "cost", f"g{w}": "gross"}), btc)[0] for w, r in enumerate(runs)]
        md += [f"## {sig} — {mode}", ""] + [f"- {l}" for l in st] + ["", "요일별 단독(전체): " + " | ".join(f"{'월화수목금토일'[w]} {p.split(': ')[1]}" for w, p in enumerate(per)), ""]
        print(sig, mode, st[0], st[1], st[2], flush=True)
Path("results/xs_tranche.md").write_text("\n".join(md), encoding="utf-8")
print("\n".join(md))
