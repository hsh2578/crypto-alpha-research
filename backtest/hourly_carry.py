"""시간 단위 펀딩 캐리 간이 검증 (바이낸스 선물 숏 + 현물 롱, 현물은 1h 지수가격으로 대리), 2023-01 ~.
예측: 다음 정산 펀딩 ≈ 구간 프리미엄 평균 p̄ + clamp(금리 − p̄, ±0.05%), p = 마크/지수 − 1 (1h 종가), 금리 = 0.01%×구간/8h.
A 시간 캐리: 매 정각 예측 연율(pred×8760/구간) ≥ 진입 → 진입, < 연 5% → 청산.  A' 일 캐리: 같은 규칙을 00:00 에만 판단.
B 정산 저격: 정산 1시간 전 pred ≥ 기준 → 진입, 정산 직후(1시간 뒤) 청산.
손익(시간): 정산 시 펀딩 수취 − 선물 수익률 + 지수 수익률. 비용 편도: 선물 지정가 0.02%+0.01%, 현물 0.10%+0.03%.
자본: 슬롯 10개, 슬롯당 현물 명목 n + 선물 증거금 0.5n. 유니버스: 그날 바이낸스 상위 50. 양(+)의 펀딩만(현물 숏 불가).
실행: python -m backtest.hourly_carry → results/hourly_carry_v1.md"""
from __future__ import annotations

from datetime import date
from pathlib import Path

import polars as pl

from research.ic import perf

RAW = "D:/crypto-data/raw"
PANEL = "D:/crypto-data/panel/daily.parquet"
START = date(2023, 1, 1)
K, EXIT = 10, 0.05
COST = {"maker": 0.0003 + 0.0013, "taker": 0.0008 + 0.0013}   # 선물 + 현물, 편도
H = 3_600_000


def load(hedge: str = "index", prem: str = "mark") -> pl.DataFrame:
    """hedge: index(지수가격 대리) | spot(현물 1h 종가, 없는 종목은 제외). prem: mark(마크/지수) | premium(프리미엄지수 1h OHLC 평균)."""
    uni = (pl.scan_parquet(PANEL).filter(pl.col("in_top50") & (pl.col("date") >= START)).select("date", "symbol").collect())
    syms = uni["symbol"].unique().to_list()

    def px(ds, name):
        return (pl.scan_parquet(f"{RAW}/{ds}/**/*.parquet", hive_partitioning=True)
                  .filter(pl.col("symbol").is_in(syms) & (pl.col("year") >= START.year))
                  .select("symbol", "ts", pl.col("close").alias(name)))
    df = (px("um_klines_1h", "perp").join(px("um_markprice_1h", "mark"), on=["symbol", "ts"])
            .join(px("um_indexprice_1h", "idx"), on=["symbol", "ts"]).collect())
    if prem == "premium":
        pr = (pl.scan_parquet(f"{RAW}/um_premium_1h/**/*.parquet", hive_partitioning=True)
                .filter(pl.col("symbol").is_in(syms)).select("symbol", "ts", ((pl.col("open") + pl.col("high") + pl.col("low") + pl.col("close")) / 4).alias("prem")).collect())
        df = df.join(pr, on=["symbol", "ts"], how="inner")
    if hedge == "spot":
        sp = (pl.scan_parquet(f"{RAW}/spot_klines_1h/**/*.parquet", hive_partitioning=True)
                .filter(pl.col("year") >= START.year).select("symbol", "ts", pl.col("close").alias("spot")).collect())
        sp = pl.concat([sp, sp.with_columns(("1000" + pl.col("symbol")).alias("symbol"))])   # 1000PEPE 선물 ↔ PEPE 현물(수익률은 배수 무관)
        df = df.join(sp.unique(["symbol", "ts"]), on=["symbol", "ts"], how="inner").drop("idx").rename({"spot": "idx"})
    df = df.with_columns((pl.col("ts") + H).alias("e")).sort("symbol", "e")          # e = 시간봉 종가 시각(판단 시각)
    df = df.with_columns((pl.col("prem") if prem == "premium" else (pl.col("mark") / pl.col("idx") - 1)).alias("p"),
                         pl.when(pl.col("e") - pl.col("e").shift(1).over("symbol") == H)
                           .then(pl.col("perp") / pl.col("perp").shift(1).over("symbol") - 1).alias("r_perp"),
                         pl.when(pl.col("e") - pl.col("e").shift(1).over("symbol") == H)
                           .then(pl.col("idx") / pl.col("idx").shift(1).over("symbol") - 1).alias("r_idx"))
    fu = (pl.scan_parquet(f"{RAW}/um_funding/**/*.parquet", hive_partitioning=True)
            .filter(pl.col("symbol").is_in(syms) & (pl.col("year") >= START.year))
            .select("symbol", (pl.col("ts") // 60_000 * 60_000).alias("T"), "funding_rate", "interval_hours").collect()
            .unique(["symbol", "T"]).sort("symbol", "T"))
    # 이번 시간 종가에 정산된 펀딩
    df = df.join(fu.select("symbol", pl.col("T").alias("e"), pl.col("funding_rate").alias("f_now")), on=["symbol", "e"], how="left")
    # 다음 정산(T > e)
    nxt = fu.select("symbol", pl.col("T").alias("T_next"), pl.col("interval_hours").alias("I"), pl.col("funding_rate").alias("f_next"))
    df = (df.sort("e").join_asof(nxt.with_columns((pl.col("T_next") - 1).alias("key")).sort("key"),
                                 left_on="e", right_on="key", by="symbol", strategy="forward").drop("key").sort("symbol", "e"))
    df = df.filter(pl.col("T_next").is_not_null())
    # 구간 프리미엄 누적 평균 → 예측
    df = df.with_columns(pl.col("p").cum_sum().over("symbol", "T_next").alias("_s"),
                         pl.col("p").cum_count().over("symbol", "T_next").alias("_n"))
    pbar = pl.col("_s") / pl.col("_n")
    rate = 0.0001 * pl.col("I") / 8
    df = df.with_columns((pbar + (rate - pbar).clip(-0.0005, 0.0005)).alias("pred"),
                         ((pl.col("T_next") - pl.col("e")) // H).alias("h_left"),
                         pl.from_epoch("e", time_unit="ms").dt.date().alias("date"),
                         pl.from_epoch("e", time_unit="ms").dt.hour().alias("hour")).drop("_s", "_n")
    return df.join(uni.with_columns(pl.lit(True).alias("uni")), on=["date", "symbol"], how="left").with_columns(pl.col("uni").fill_null(False))


def accuracy(df: pl.DataFrame) -> str:
    x = df.filter(pl.col("uni") & (pl.col("h_left") == 1) & pl.col("pred").is_not_null())
    c = x.select(pl.corr("pred", "f_next")).item()
    mae = (x["pred"] - x["f_next"]).abs().mean()
    lines = [f"정산 1시간 전 예측 vs 실제 (상위 50, {x.height:,}건): 상관 {c:.3f}, 평균 절대오차 {mae * 100:.4f}%p", "",
             "| 예측 ≥ | 건수 | 실제 평균 | 실제 ≥ 같은 기준 비율 |", "|---|---|---|---|"]
    for th in (0.001, 0.003, 0.005, 0.01):
        y = x.filter(pl.col("pred") >= th)
        if y.height:
            lines.append(f"| {th:.1%} | {y.height:,} | {y['f_next'].mean():.3%} | {(y['f_next'] >= th).mean():.0%} |")
    return "\n".join(lines)


def simulate(df: pl.DataFrame, mode: str, entry: float = 0.2, daily: bool = False, snipe: float | None = None) -> pl.DataFrame:
    c = COST[mode]
    n = (1 / K) / 1.5
    pos: dict[str, int] = {}
    rows = []
    for (e,), g in sorted(df.group_by("e"), key=lambda t: t[0]):
        info = {r["symbol"]: r for r in g.iter_rows(named=True)}
        pnl = cost = fund = 0.0
        for s in list(pos):
            r = info.get(s)
            if r is None:
                continue
            pnl += n * ((r["f_now"] or 0.0) - (r["r_perp"] or 0.0) + (r["r_idx"] or 0.0))
            fund += n * (r["f_now"] or 0.0)
            pos[s] += 1
        decide = (not daily) or info and next(iter(info.values()))["hour"] == 0
        if decide:
            for s in list(pos):
                r = info.get(s)
                if snipe is not None:
                    out = pos[s] >= 1
                else:
                    out = r is None or r["pred"] is None or r["pred"] * 8760 / r["I"] < EXIT
                if out:
                    cost += n * c
                    del pos[s]
            cands = []
            for s, r in info.items():
                if s in pos or not r["uni"] or r["pred"] is None:
                    continue
                if snipe is not None:
                    if r["h_left"] == 1 and r["pred"] >= snipe:
                        cands.append((r["pred"], s))
                elif r["pred"] * 8760 / r["I"] >= entry:
                    cands.append((r["pred"] * 8760 / r["I"], s))
            for _, s in sorted(cands, reverse=True)[:K - len(pos)]:
                pos[s] = 0
                cost += n * c
        rows.append({"e": e, "pnl": pnl, "fund": fund, "cost": cost, "n": len(pos)})
    out = pl.DataFrame(rows).with_columns(pl.from_epoch("e", time_unit="ms").dt.date().alias("date"))
    return out.group_by("date").agg(pl.col("pnl", "fund", "cost").sum(), pl.col("n").mean()).sort("date").with_columns((pl.col("pnl") - pl.col("cost")).alias("r"))


def row(name: str, d: pl.DataFrame) -> str:
    p = perf(d["r"])
    y = d.group_by(pl.col("date").dt.year().alias("y")).agg(((pl.col("r") + 1).product() - 1).alias("v")).sort("y")
    return (f"| {name} | {p['ann']:+.1%} | {p['sharpe']:.1f} | {p['mdd']:+.1%} | {d['fund'].mean() * 365:+.1%} | {(d['pnl'] - d['fund']).mean() * 365:+.1%} | "
            f"{-d['cost'].mean() * 365:+.1%} | {d['n'].mean():.1f} | " + ", ".join(f"{a} {b:+.1%}" for a, b in y.iter_rows()) + " |")


def main() -> None:
    import sys
    combos = [("index", "mark"), ("spot", "mark"), ("spot", "premium")] if "--all" in sys.argv else [("index", "mark")]
    md = ["# 시간 단위 펀딩 캐리 v1", "", __doc__ or ""]
    for hedge, prem in combos:
        df = load(hedge, prem)
        md += ["", f"## 헤지={hedge}, 예측 입력={prem} (종목 {df['symbol'].n_unique()})", "", accuracy(df), "",
               "| 전략 | 연율 | 샤프 | MDD | 연 펀딩 | 연 가격(헤지 잔차) | 연 비용 | 평균 보유 | 연도별 |", "|---|---|---|---|---|---|---|---|---|"]
        for mode in ("maker", "taker"):
            md.append(row(f"A 시간 캐리 진입 20% ({mode})", simulate(df, mode)))
            md.append(row(f"A' 일 캐리 진입 20% ({mode})", simulate(df, mode, daily=True)))
            for th in (0.003, 0.005):
                md.append(row(f"B 정산 저격 ≥{th:.1%} ({mode})", simulate(df, mode, snipe=th)))
        print("\n".join(md[-12:]), flush=True)
    text = "\n".join(md)
    Path("results/hourly_carry_v1.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
