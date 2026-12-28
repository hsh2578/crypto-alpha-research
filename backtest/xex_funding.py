"""간이 거래소 간 펀딩 차익 — 바이낸스 vs 바이빗 / 하이퍼리퀴드, 같은 코인 무기한 선물 롱·숏(가격 위험 상쇄).
일별 펀딩 합계 차이 d = 바이낸스 − 상대 거래소. s7 = d 의 7일 평균 × 365.
|s7| ≥ 진입 → 펀딩 높은 쪽 숏 + 낮은 쪽 롱. s7×방향 < 연 5% → 청산. 동시 최대 10쌍, 신규는 |s7| 큰 순.
t 종가 판단 → t+1 펀딩 차이 수취. 비용: 진입·청산 때 다리 2개 × 0.08%. 유니버스: 그날 바이낸스 상위 50.
자본: 슬롯 10개, 슬롯당 다리별 명목 = 자본 × m/2 (m = 다리별 레버리지).
미반영: 두 거래소 간 가격 괴리(청산 시 손익), 거래소 간 자금 이동, 거래소 파산.
실행: python -m backtest.xex_funding → results/xex_funding_v1.md"""
from __future__ import annotations

from datetime import date, datetime, timezone
from pathlib import Path

import polars as pl

from research.ic import perf

PANEL = "D:/crypto-data/panel/daily.parquet"
RAW = Path("D:/crypto-data/raw/xex_funding")
K, EXIT, LEG_COST = 10, 0.05, 0.0008
ENTRIES = [0.10, 0.20, 0.40]
LEVS = [1, 2, 3]


def venue_daily(venue: str) -> pl.DataFrame:
    parts = [pl.read_parquet(f).with_columns(pl.lit(f.stem).alias("symbol")) for f in (RAW / venue).glob("*.parquet")]
    df = pl.concat([p for p in parts if p.height])
    return (df.with_columns(pl.from_epoch("ts", time_unit="ms").dt.date().alias("date"))
              .group_by("symbol", "date").agg(pl.col("rate").sum().alias("f_other")))


def spreads(venue: str) -> pl.DataFrame:
    b = (pl.scan_parquet(PANEL).filter(pl.col("listed") & pl.col("funding_sum").is_not_null())
           .select("date", "symbol", "in_top50", "high", "low", "close", pl.col("funding_sum").alias("f_bin")).collect())
    df = b.join(venue_daily(venue), on=["symbol", "date"], how="inner").sort("symbol", "date")
    df = df.with_columns((pl.col("f_bin") - pl.col("f_other")).alias("d"))
    df = df.with_columns((pl.col("d").rolling_mean(7, min_samples=5).over("symbol") * 365).alias("s7"),
                         pl.col("d").shift(-1).over("symbol").alias("d_next"),
                         (pl.max_horizontal(pl.col("high").shift(-1).over("symbol") / pl.col("close") - 1,
                                            1 - pl.col("low").shift(-1).over("symbol") / pl.col("close"))).alias("move_next"))
    return df


def simulate(df: pl.DataFrame, entry: float) -> pl.DataFrame:
    """일별 [date, pnl(다리 명목 1 기준 슬롯 평균), n_pos, cost, max_move]."""
    by_date = {d: g for (d,), g in df.group_by("date")}
    pos: dict[str, int] = {}   # symbol → 방향(+1 = 바이낸스 숏·상대 롱)
    rows = []
    for d in sorted(by_date):
        g = by_date[d]
        info = {r["symbol"]: r for r in g.iter_rows(named=True)}
        cost = 0.0
        for s in list(pos):
            r = info.get(s)
            if r is None or r["s7"] is None or r["s7"] * pos[s] < EXIT:
                del pos[s]
                cost += 2 * LEG_COST
        cands = sorted((r for r in info.values() if r["in_top50"] and r["s7"] is not None and abs(r["s7"]) >= entry
                        and r["symbol"] not in pos), key=lambda r: -abs(r["s7"]))
        for r in cands[:K - len(pos)]:
            pos[r["symbol"]] = 1 if r["s7"] > 0 else -1
            cost += 2 * LEG_COST
        carry = sum(pos[s] * (info[s]["d_next"] or 0.0) for s in pos)
        mv = max((info[s]["move_next"] or 0.0 for s in pos), default=0.0)
        rows.append({"date": d, "carry": carry / K, "cost": cost / K, "n_pos": len(pos), "max_move": mv})
    return pl.DataFrame(rows)


def report(venue: str) -> str:
    df = spreads(venue)
    lo, hi = df["date"].min(), df["date"].max()
    lines = [f"## 바이낸스 vs {venue} ({lo} ~ {hi}, 종목 {df['symbol'].n_unique()})", "",
             "| 진입 기준(연) | m | 연율 | 샤프 | MDD | 연 펀딩 수취 | 연 비용 | 평균 보유 쌍 | 하루 1/m×0.8 넘는 급변 일수 |",
             "|---|---|---|---|---|---|---|---|---|"]
    # 연도별 표 재료
    yearly = []
    for e in ENTRIES:
        sim = simulate(df, e)
        for m in LEVS:
            r = (sim["carry"] - sim["cost"]) * m / 2
            p = perf(r)
            risky = (sim["max_move"] > 0.8 / m).sum()
            lines.append(f"| {e:.0%} | {m} | {p['ann']:+.1%} | {p['sharpe']:.2f} | {p['mdd']:+.1%} | "
                         f"{sim['carry'].mean() * 365 * m / 2:+.1%} | {-sim['cost'].mean() * 365 * m / 2:+.1%} | "
                         f"{sim['n_pos'].mean():.1f} | {risky} |")
            if m == 2:
                y = (sim.with_columns(((pl.col("carry") - pl.col("cost")) * m / 2).alias("r"))
                        .group_by(pl.col("date").dt.year().alias("y")).agg(((pl.col("r") + 1).product() - 1).alias("ret"))
                        .sort("y"))
                yearly.append((e, y))
    lines += ["", "연도별 수익(m=2):", "", "| 진입 기준 | " + " | ".join(str(v) for v in yearly[0][1]["y"]) + " |",
              "|---|" + "---|" * yearly[0][1].height]
    for e, y in yearly:
        lines.append(f"| {e:.0%} | " + " | ".join(f"{v:+.1%}" for v in y["ret"]) + " |")
    return "\n".join(lines)


def main() -> None:
    md = "# 거래소 간 펀딩 차익 v1\n\n" + (__doc__ or "") + "\n\n"
    for v in ("bybit", "hyperliquid"):
        if (RAW / v).exists():
            md += report(v) + "\n\n"
    Path("results/xex_funding_v1.md").write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
