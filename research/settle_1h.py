"""후보 3: 펀딩 정산 직후 1시간 — 방금 정산된 펀딩이 높은 코인 롱 (2026-12-29).

사전 고정(결과 보기 전):
  정산 시각 T ∈ {00,08,16} UTC, 전일 상위 50 유니버스. 신호 = T 에 정산된 펀딩비(T 시점에 공개).
  주 전략: 펀딩 상위 10 동일가중 롱 − 유니버스 동일가중 숏(시장 중립), T 시가 → T+1h 시가.
  참고: 롱만(시장 노출 포함). 펀딩 정산은 보유 구간 밖이라 손익에 없음(1시간 주기 코인의 T+1 정산은 무시).
  비용: 정산마다 진입·청산 → 시장중립 4×편도, 롱만 2×편도. 편도 2.85 / 3.0 / 7.1 / 10bp.
  설계 2023, 시험 2024-01~2026-10. 통과 = 시험 기간 강화학습 비용 후 t ≥ 2.4, 설계 기간도 양수.
실행: python -m research.settle_1h → results/settle_1h_v1.md
"""
from __future__ import annotations

import math
from pathlib import Path

import duckdb
import polars as pl

RAW = "D:/crypto-data/raw"
N = 10
COSTS = {"강화학습 2.85bp": 2.85e-4, "지정가 3.0bp": 3.0e-4, "시장가 7.1bp": 7.1e-4, "알트 현실 10bp": 10e-4}


def load() -> pl.DataFrame:
    uni = (pl.read_parquet("D:/crypto-data/panel/daily.parquet", columns=["date", "symbol", "in_top50", "listed"])
             .filter(pl.col("in_top50") & pl.col("listed") & (pl.col("date") >= pl.date(2022, 12, 1)))
             .with_columns((pl.col("date") + pl.duration(days=1)).alias("date")).select("date", "symbol"))
    syms = ",".join(repr(s) for s in uni["symbol"].unique().to_list())
    q = lambda ds, col: duckdb.sql(f"""select symbol, ts, {col} from read_parquet('{RAW}/{ds}/*/*/*.parquet', hive_partitioning=1)
                                       where symbol in ({syms}) and ts >= 1669852800000""").pl()
    kl = q("um_klines_1h", "open").unique(["symbol", "ts"]).sort("symbol", "ts")
    fu = (q("um_funding", "funding_rate as fr").with_columns(((pl.col("ts") // 3_600_000) * 3_600_000).alias("ts"))
          .group_by("symbol", "ts").agg(pl.col("fr").sum()))
    h = kl.with_columns((pl.col("open").shift(-1).over("symbol") / pl.col("open") - 1).alias("r"),
                        (pl.col("ts").shift(-1).over("symbol") - pl.col("ts") == 3_600_000).alias("cont"))
    h = h.join(fu, on=["symbol", "ts"], how="left").with_columns(pl.from_epoch("ts", time_unit="ms").alias("t"))
    h = h.filter((pl.col("t").dt.hour() % 8 == 0) & pl.col("cont") & pl.col("r").is_not_null() & (pl.col("t") >= pl.datetime(2023, 1, 1)))
    return h.with_columns(pl.col("t").dt.date().alias("date")).join(uni, on=["date", "symbol"], how="inner")


def events(h: pl.DataFrame) -> pl.DataFrame:
    g = h.filter(pl.col("fr").is_not_null()).with_columns(pl.col("fr").rank("ordinal", descending=True).over("t").alias("rk"),
                                                          pl.len().over("t").alias("n"))
    return (g.filter(pl.col("n") >= 30).group_by("t")
             .agg(pl.col("r").filter(pl.col("rk") <= N).mean().alias("top"), pl.col("r").mean().alias("uni"))
             .with_columns((pl.col("top") - pl.col("uni")).alias("ls")).sort("t"))


def stats(x: pl.Series, cost: float) -> dict:
    net = x - cost
    per_year = 3 * 365
    return {"gross_bp": x.mean() * 1e4, "ann": net.mean() * per_year, "t": net.mean() / net.std() * math.sqrt(net.len()),
            "t_gross": x.mean() / x.std() * math.sqrt(x.len())}


def main() -> None:
    e = events(load())
    md = ["# 후보 3 — 펀딩 정산 직후 1시간", "",
          "정산(00·08·16 UTC)마다 펀딩 상위 10 롱, T 시가→T+1h 시가. 연율 = 정산당 순수익 × 1,095(단리, 레버리지 1).", ""]
    for lab, col, k in (("시장 중립 (상위10 − 유니버스)", "ls", 4), ("롱만 (참고)", "top", 2)):
        md += [f"## {lab}", "", "| 기간 | 정산당 비용 전(bp) | t(비용 전) | 비용 | 연 순수익 | t(비용 후) |", "|---|---|---|---|---|---|"]
        for pl_, a, b in (("설계 2023", 2023, 2023), ("시험 2024~26", 2024, 2026), ("2024", 2024, 2024), ("2025", 2025, 2025), ("2026", 2026, 2026)):
            x = e.filter(pl.col("t").dt.year().is_between(a, b))[col]
            for cn, c in COSTS.items():
                s = stats(x, k * c)
                md.append(f"| {pl_} | {s['gross_bp']:+.2f} | {s['t_gross']:.1f} | {cn} | {s['ann']:+.1%} | {s['t']:.1f} |")
        md.append("")
    Path("results/settle_1h_v1.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
