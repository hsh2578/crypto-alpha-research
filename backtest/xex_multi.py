"""다거래소 펀딩 차익 — 최근 ~80일(공개 REST 이력 한계로 공통 구간), 거래소 조합별 비교.
거래소별 일 펀딩 합계 f_v, 7일 평균 m7_v. 쌍 (a 숏, b 롱) 의 s7 = (m7_a − m7_b)×365. 'spot' 은 바이낸스 현물(펀딩 0, 롱 다리만).
코인당 1쌍, |s7| 최대 쌍으로 진입(≥ 진입 기준), s7 < 연 5% 청산, 동시 최대 K 쌍. 비용 다리당 0.08% × 2(진입·청산 각각).
t+1 펀딩 차이 수취, 슬롯당 다리 명목 = 자본×m/2. 유니버스: 바이낸스 상위 50. 미반영: 거래소 간 가격 괴리, 자금 이동.
실행: python -m backtest.xex_multi → results/xex_multi_v1.md"""
from __future__ import annotations

from itertools import permutations
from pathlib import Path

import polars as pl

from backtest.xex_funding import RAW, venue_daily
from research.ic import perf

PANEL = "D:/crypto-data/panel/daily.parquet"
EXIT, LEG = 0.05, 0.0008
SETS = {"바이낸스+바이빗": ["binance", "bybit"],
        "5거래소": ["binance", "bybit", "okx", "bitget", "gate"],
        "5거래소+현물": ["binance", "bybit", "okx", "bitget", "gate", "spot"],
        "바이낸스 현물캐리(v1 구조)": ["binance", "spot"],
        "5거래소+HL+현물": ["binance", "bybit", "okx", "bitget", "gate", "hyperliquid", "spot"]}


def load() -> pl.DataFrame:
    b = (pl.scan_parquet(PANEL).filter(pl.col("listed"))
           .select("date", "symbol", "in_top50", pl.col("funding_sum").alias("binance"),
                   pl.when(pl.col("spot_close").is_not_null()).then(0.0).alias("spot")).collect())
    for v in ("bybit", "okx", "bitget", "gate", "hyperliquid"):
        b = b.join(venue_daily(v).rename({"f_other": v}), on=["symbol", "date"], how="left")
    start = max(venue_daily(v)["date"].min() for v in ("okx", "gate", "bitget")) + pl.duration(days=2)
    start = pl.select(start).item()
    return b.filter(pl.col("date") >= start).sort("symbol", "date")


def simulate(df: pl.DataFrame, venues: list[str], entry: float, K: int) -> pl.DataFrame:
    df = df.with_columns([pl.col(v).rolling_mean(7, min_samples=5).over("symbol").alias(f"m7_{v}") for v in venues] +
                         [pl.col(v).shift(-1).over("symbol").alias(f"n_{v}") for v in venues])
    pairs = [(a, b) for a, b in permutations(venues, 2) if a != "spot"]   # 현물은 숏 불가
    pos: dict[str, tuple[str, str]] = {}
    rows = []
    for (d,), g in sorted(df.group_by("date"), key=lambda x: x[0]):
        info = {r["symbol"]: r for r in g.iter_rows(named=True)}

        def s7(r, a, b):
            x, y = r[f"m7_{a}"], r[f"m7_{b}"]
            return None if x is None or y is None else (x - y) * 365

        cost = 0.0
        for s, (a, b) in list(pos.items()):
            r = info.get(s)
            v = s7(r, a, b) if r else None
            if v is None or v < EXIT:
                del pos[s]
                cost += 2 * LEG
        cands = []
        for s, r in info.items():
            if s in pos or not r["in_top50"]:
                continue
            best = max(((s7(r, a, b), a, b) for a, b in pairs if s7(r, a, b) is not None), default=None)
            if best and best[0] >= entry:
                cands.append((best[0], s, best[1], best[2]))
        for v, s, a, b in sorted(cands, reverse=True)[:K - len(pos)]:
            pos[s] = (a, b)
            cost += 2 * LEG
        carry = sum((info[s][f"n_{a}"] or 0.0) - (info[s][f"n_{b}"] or 0.0) for s, (a, b) in pos.items())
        rows.append({"date": d, "carry": carry / K, "cost": cost / K, "n": len(pos)})
    return pl.DataFrame(rows).head(-1)   # 마지막 날은 다음 날 펀딩 없음


def main() -> None:
    df = load()
    cover = {v: df.filter(pl.col(v).is_not_null() & pl.col("in_top50"))["symbol"].n_unique() for v in
             ("binance", "bybit", "okx", "bitget", "gate", "hyperliquid", "spot")}
    md = ["# 다거래소 펀딩 차익 v1", "", __doc__ or "", "",
          f"구간 {df['date'].min()} ~ {df['date'].max()} ({df['date'].n_unique()}일). 상위 50 중 거래소별 데이터 있는 종목 수: {cover}", "",
          "| 거래소 조합 | 진입(연) | K | m | 구간 수익 | 연율 | 샤프 | MDD | 연 펀딩 수취 | 연 비용 | 평균 보유 쌍 |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, vs in SETS.items():
        for e in (0.10, 0.20):
            for K in (3, 10):
                sim = simulate(df, vs, e, K)
                for m in (2, 3):
                    r = (sim["carry"] - sim["cost"]) * m / 2
                    p = perf(r)
                    tot = (1 + r).product() - 1
                    md.append(f"| {name} | {e:.0%} | {K} | {m} | {tot:+.2%} | {p['ann']:+.1%} | {p['sharpe']:.1f} | {p['mdd']:+.1%} | "
                              f"{sim['carry'].mean() * 365 * m / 2:+.1%} | {-sim['cost'].mean() * 365 * m / 2:+.1%} | {sim['n'].mean():.1f} |")
    text = "\n".join(md)
    Path("results/xex_multi_v1.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
