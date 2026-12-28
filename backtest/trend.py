"""간이 추세추종 백테스트 — Zarattini·Pagani·Barbon "Catching Crypto Trends"(2025) 단순 재현.
각 기간 L: 종가 > 직전 L일 최고가 → 진입, 종가 < 오늘 포함 L일 (최고+최저)/2 → 청산. 9개 L 상태 평균 = 신호(0~1).
유니버스: 전일까지 30일 평균 거래대금 상위 20(바이낸스 USDT 무기한, listed). 롱만, 레버리지 없음(총비중 ≤ 1).
가중 A: 신호/20 동일가중.  B: 신호 × (1/변동성) / Σ(1/변동성)  (60일 실현변동성, 유니버스 전체 기준).
t 종가 신호 → t+1 종가-종가 수익(1일 지연). 비용: 회전율 × 0.10%. 펀딩: 롱 비중 × 그날 바이낸스 펀딩 합계 차감.
실행: python -m backtest.trend → results/trend_v1.md"""
from __future__ import annotations

import math
import polars as pl

from research.ic import perf

PANEL = "D:/crypto-data/panel/daily.parquet"
LOOKBACKS = [5, 10, 20, 30, 60, 90, 150, 250, 360]
TOP, COST, VOL_WIN = 20, 0.001, 60
PERIODS = [("전체", "2021-01-01", "2026-12-31"), ("2021 강세", "2021-01-01", "2021-12-31"),
           ("2022 하락", "2022-01-01", "2022-12-31"), ("2023-24 회복", "2023-01-01", "2024-12-31"),
           ("2025-26 저펀딩", "2025-01-01", "2026-12-31")]


def donchian_state(close: list, high: list, low: list, L: int) -> list[float]:
    """0/1 상태. 진입: close[t] > max(high[t-L..t-1]). 청산: close[t] < (max(high[t-L+1..t]) + min(low[t-L+1..t]))/2."""
    st, on = [0.0] * len(close), False
    for t in range(L, len(close)):
        if not on:
            on = close[t] > max(high[t - L:t])
        else:
            on = close[t] >= (max(high[t - L + 1:t + 1]) + min(low[t - L + 1:t + 1])) / 2
        st[t] = float(on)
    return st


def signals(df: pl.DataFrame) -> pl.DataFrame:
    parts = []
    for (sym,), g in df.group_by("symbol"):
        g = g.sort("date")
        c, h, l = (g[k].to_list() for k in ("close", "high", "low"))
        sts = [donchian_state(c, h, l, L) for L in LOOKBACKS]
        parts.append(g.select("date", "symbol").with_columns(pl.Series("sig", [sum(x) / len(LOOKBACKS) for x in zip(*sts)])))
    return pl.concat(parts)


def run() -> dict:
    df = (pl.scan_parquet(PANEL).filter(pl.col("listed") & (pl.col("quote_volume") > 0))
            .select("date", "symbol", "high", "low", "close", "quote_volume", "funding_sum").collect().sort("symbol", "date"))
    df = df.with_columns((pl.col("close") / pl.col("close").shift(1).over("symbol") - 1).alias("ret"))
    df = df.with_columns(pl.when(pl.col("ret") > 10).then(None).otherwise(pl.col("ret")).alias("ret"))   # 글리치 2건(M2 와 동일 규칙)
    df = df.with_columns(
        pl.col("quote_volume").rolling_mean(30, min_samples=20).shift(1).over("symbol").alias("qv30"),
        (pl.col("ret").rolling_std(VOL_WIN, min_samples=40).over("symbol") * math.sqrt(365)).alias("vol"))
    df = df.join(signals(df), on=["date", "symbol"])
    df = df.with_columns(pl.col("qv30").rank("ordinal", descending=True).over("date").alias("rk"))
    uni = df.filter((pl.col("rk") <= TOP) & pl.col("vol").is_not_null() & (pl.col("vol") > 0))
    uni = uni.with_columns(
        (pl.col("sig") / TOP).alias("w_A"),
        (pl.col("sig") / pl.col("vol") / (1 / pl.col("vol")).sum().over("date")).alias("w_B"))
    # 다음 날 수익·펀딩 붙이기
    nxt = df.select("date", "symbol", pl.col("ret").fill_null(0.0).alias("r1"), pl.col("funding_sum").fill_null(0.0).alias("f1"))
    nxt = nxt.with_columns(pl.col("date") - pl.duration(days=1))
    j = uni.join(nxt, on=["date", "symbol"], how="left").with_columns(pl.col("r1").fill_null(0.0), pl.col("f1").fill_null(0.0))
    out = {}
    for w in ("w_A", "w_B"):
        wt = j.select("date", "symbol", pl.col(w).alias("w"), "r1", "f1")
        dates = wt.select("date").unique().sort("date").with_columns(pl.col("date").shift(1).alias("prev"))
        prev = (wt.join(dates.select(pl.col("prev").alias("date"), pl.col("date").alias("cur")), on="date")
                  .select(pl.col("cur").alias("date"), "symbol", pl.col("w").alias("wp")))
        b = wt.join(prev, on=["date", "symbol"], how="full", coalesce=True).with_columns(pl.col("w", "wp", "r1", "f1").fill_null(0.0))
        daily = (b.group_by("date").agg((pl.col("w") * (pl.col("r1") - pl.col("f1"))).sum().alias("gross"),
                                        (pl.col("w") - pl.col("wp")).abs().sum().alias("turn"),
                                        pl.col("w").sum().alias("expo"),
                                        (pl.col("w") * pl.col("f1")).sum().alias("fund"))
                  .sort("date").with_columns((pl.col("gross") - pl.col("turn") * COST).alias("net")))
        out[w] = daily
    btc = df.filter(pl.col("symbol") == "BTCUSDT").select("date", pl.col("ret").shift(-1).fill_null(0.0).alias("net"))
    out["BTC 보유"] = btc
    ew = j.group_by("date").agg(pl.col("r1").mean().alias("net")).sort("date")
    out["상위20 동일가중 보유"] = ew
    return out


def table(out: dict) -> str:
    from datetime import date
    rows = ["| 전략 | 구간 | 연율 | 샤프 | MDD | 평균 노출 | 연 펀딩 비용 | 연 거래비용 |", "|---|---|---|---|---|---|---|---|"]
    names = {"w_A": "추세 A 동일가중", "w_B": "추세 B 역변동성"}
    for k, d in out.items():
        for nm, a, b in PERIODS:
            s = d.filter(pl.col("date").is_between(date.fromisoformat(a), date.fromisoformat(b)))
            p = perf(s["net"])
            ex = f"{s['expo'].mean():.2f}" if "expo" in s.columns else "-"
            fd = f"{s['fund'].mean() * 365:+.1%}" if "fund" in s.columns else "-"
            tc = f"{s['turn'].mean() * COST * 365:+.1%}" if "turn" in s.columns else "-"
            rows.append(f"| {names.get(k, k)} | {nm} | {p['ann']:+.1%} | {p['sharpe']:.2f} | {p['mdd']:+.1%} | {ex} | {fd} | {tc} |")
    return "\n".join(rows)


def main() -> None:
    from pathlib import Path
    t = table(run())
    md = "# 추세추종 v1 (Zarattini 단순 재현)\n\n" + (__doc__ or "") + "\n\n" + t + "\n"
    Path("results/trend_v1.md").write_text(md, encoding="utf-8")
    print(t)


if __name__ == "__main__":
    main()
