"""펀딩 차익 — 현실 비용판. xex_multi 대비 추가 반영:
- 거래소별 수수료(VIP0 가정, %): 테이커 binance 0.05 / bybit 0.055 / okx 0.05 / bitget 0.06 / gate 0.05 / hyperliquid 0.045 / 바이낸스 현물 0.10,
  + 슬리피지 0.03. 지정가 시나리오: 메이커 0.02(HL 0.015, 현물 0.10) + 불리 체결 0.01.
- 거래소 간 가격 괴리: 다리별 그 거래소 일봉 종가 수익률로 가격 손익(숏 −r_a, 롱 +r_b) 계산.
- 펀딩 정산 시점: 정산분을 (D 00:00, D+1 00:00] 구간 D 로 묶음 → D−1 종가(=D 00:00) 판단 직후 진입분만 수취.
- 증거금: 선물 다리 3배 + 필요증거금의 50% 여유 → 선물 다리 자본 = 명목×0.5, 현물 다리 = 명목×1.
  매일 종가에 거래소 간 증거금 재배분 가정(이체 수수료·지연 미반영).
- 청산: 선물 다리 장중 불리 변동(전일 종가 대비 고가/저가)이 49.5% 이상 → 그 다리 증거금+수수료 0.5% 손실, 쌍 강제 종료.
- 청산 시 반대 다리 동시 종료(이익 ≤ 청산선). 같은 코인 확인: 바이낸스 대비 일간 수익률 차 14일 평균 < 1% 인 거래소만.
- 회전 억제 옵션: 최소 보유 일수(그 전에는 s7 < 0 일 때만 청산).
신호: s7 = (거래소 a 7일 평균 펀딩 − b)×365, 코인당 1쌍(최대 s7), 진입 ≥ 기준, 청산 < 연 5%. 동시 K 쌍, 슬롯 자본 1/K.
실행: python -m backtest.xex_real → results/xex_real_v1.md"""
from __future__ import annotations

from datetime import timedelta
from itertools import permutations
from pathlib import Path

import polars as pl

from research.ic import perf

PANEL = "D:/crypto-data/panel/daily.parquet"
RAW = Path("D:/crypto-data/raw")
FEE = {"taker": {"binance": .0005, "bybit": .00055, "okx": .0005, "bitget": .0006, "gate": .0005, "hyperliquid": .00045, "spot": .001},
       "maker": {"binance": .0002, "bybit": .0002, "okx": .0002, "bitget": .0002, "gate": .0002, "hyperliquid": .00015, "spot": .001}}
SLIP = {"taker": .0003, "maker": .0001}
EXIT, LIQ, LIQ_FEE = 0.05, 0.495, 0.005
CAP = {"spot": 1.0}          # 다리 명목 대비 자본, 선물은 0.5


def _bucket(ts: pl.Expr) -> pl.Expr:
    return pl.from_epoch(ts - 1, time_unit="ms").dt.date()


def load(venues: list[str]) -> pl.DataFrame:
    """[symbol, date, f_v, r_v, up_v, dn_v, in_top50] wide."""
    base = (pl.scan_parquet(PANEL).filter(pl.col("listed"))
              .select("symbol", "date", "in_top50", "close", "high", "low", "spot_close").collect().sort("symbol", "date"))
    out = base.select("symbol", "date", "in_top50")
    for v in venues:
        if v == "binance":
            f = (pl.scan_parquet(str(RAW / "um_funding/**/*.parquet"), hive_partitioning=True)
                   .select("symbol", _bucket(pl.col("ts")).alias("date"), "funding_rate").group_by("symbol", "date")
                   .agg(pl.col("funding_rate").sum().alias("f")).collect())
            px = base.select("symbol", "date", "close", "high", "low")
        elif v == "spot":
            f = None
            px = base.select("symbol", "date", pl.col("spot_close").alias("close"), pl.lit(None, pl.Float64).alias("high"),
                             pl.lit(None, pl.Float64).alias("low")).drop_nulls("close")
        else:
            fs = [pl.read_parquet(p).with_columns(pl.lit(p.stem).alias("symbol")) for p in (RAW / "xex_funding" / v).glob("*.parquet")]
            f = (pl.concat([x for x in fs if x.height]).select("symbol", _bucket(pl.col("ts")).alias("date"), "rate")
                   .group_by("symbol", "date").agg(pl.col("rate").sum().alias("f")))
            ks = [pl.read_parquet(p).with_columns(pl.lit(p.stem).alias("symbol")) for p in (RAW / "xex_klines" / v).glob("*.parquet")]
            px = pl.concat(ks).select("symbol", "date", "close", "high", "low")
        px = px.sort("symbol", "date").with_columns(
            pl.when((pl.col("date") - pl.col("date").shift(1).over("symbol")).dt.total_days() == 1)
              .then(pl.col("close") / pl.col("close").shift(1).over("symbol") - 1).alias("r"),
            (pl.col("high") / pl.col("close").shift(1).over("symbol") - 1).alias("up"),
            (1 - pl.col("low") / pl.col("close").shift(1).over("symbol")).alias("dn"))
        px = px.select("symbol", "date", pl.col("r").alias(f"r_{v}"), pl.col("up").alias(f"up_{v}"), pl.col("dn").alias(f"dn_{v}"))
        if f is None:
            px = px.with_columns(pl.when(pl.col(f"r_{v}").is_not_null()).then(0.0).alias(f"f_{v}"))
        else:
            px = px.join(f.rename({"f": f"f_{v}"}), on=["symbol", "date"], how="inner")   # 가격·펀딩 둘 다 있는 날만
        out = out.join(px, on=["symbol", "date"], how="left")
    out = out.sort("symbol", "date").with_columns(
        [pl.col(f"f_{v}").rolling_mean(7, min_samples=5).over("symbol").alias(f"m7_{v}") for v in venues] +
        # 같은 코인인지 확인: 바이낸스 선물 대비 일간 수익률 차이의 14일 평균(이름만 같은 다른 토큰·글리치 거르기)
        [(pl.col(f"r_{v}") - pl.col("r_binance")).abs().rolling_mean(14, min_samples=7).over("symbol").alias(f"g14_{v}") for v in venues])
    return out


def simulate(df: pl.DataFrame, venues: list[str], entry: float, K: int, mode: str, min_hold: int, log: list | None = None) -> pl.DataFrame:
    pairs = [(a, b) for a, b in permutations(venues, 2) if a != "spot"]
    fee = {v: FEE[mode][v] + SLIP[mode] for v in venues}
    capm = {v: CAP.get(v, 0.5) for v in venues}
    pos: dict[str, list] = {}       # sym → [a, b, n(명목), 보유일]
    rows, liq_n = [], 0
    by = {d: g for (d,), g in df.group_by("date")}
    for d in sorted(by):
        info = {r["symbol"]: r for r in by[d].iter_rows(named=True)}
        pnl = cost = 0.0
        # 1) 어제 판단으로 보유한 쌍의 오늘 손익
        for s, (a, b, n, h) in list(pos.items()):
            r = info.get(s)
            if r is None:
                continue
            g = lambda k: r.get(k) or 0.0
            liq = any(v != "spot" and (r.get(f"{k}_{v}") or 0.0) >= LIQ for v, k in ((a, "up"), (b, "dn")))
            if liq:
                liq_n += 1
                # 청산 순간 반대 다리도 닫는다: 이익 = min(청산선, 그 거래소 장중 유리 극값). 현물은 종가 기준.
                if (r.get(f"up_{a}") or 0) >= LIQ:
                    ext = r.get(f"up_{b}") if b != "spot" else g(f"r_{b}")
                    other, lost = min(LIQ, max(ext or 0.0, 0.0)), capm[a]
                else:
                    ext = r.get(f"dn_{a}")
                    other, lost = min(LIQ, max(ext or 0.0, 0.0)), capm[b]
                x = n * (-lost - LIQ_FEE + other)
                pnl += x
                if log is not None:
                    log.append((d, s, a, b, 0.0, 0.0, x))
                cost += n * (fee[a] + fee[b])
                del pos[s]
                continue
            pnl += n * (g(f"f_{a}") - g(f"f_{b}") - g(f"r_{a}") + g(f"r_{b}"))
            if log is not None:
                log.append((d, s, a, b, n * (g(f"f_{a}") - g(f"f_{b}")), n * (g(f"r_{b}") - g(f"r_{a}")), 0.0))
            pos[s][3] = h + 1
        # 2) 오늘 종가 판단
        def s7(r, a, b):
            x, y = r.get(f"m7_{a}"), r.get(f"m7_{b}")
            return None if x is None or y is None else (x - y) * 365
        for s, (a, b, n, h) in list(pos.items()):
            r = info.get(s)
            v = s7(r, a, b) if r else None
            if v is None or v < 0 or (v < EXIT and h >= min_hold):
                cost += n * (fee[a] + fee[b])
                del pos[s]
        cands = []
        for s, r in info.items():
            if s in pos or not r["in_top50"]:
                continue
            ok = lambda v: v == "binance" or (r.get(f"g14_{v}") is not None and r[f"g14_{v}"] < 0.01)
            best = max(((s7(r, a, b), a, b) for a, b in pairs if s7(r, a, b) is not None and ok(a) and ok(b)
                        and r.get(f"r_{a}") is not None and r.get(f"r_{b}") is not None), default=None)
            if best and best[0] >= entry:
                cands.append((best[0], s, best[1], best[2]))
        for _, s, a, b in sorted(cands, reverse=True)[:K - len(pos)]:
            n = (1 / K) / (capm[a] + capm[b])
            pos[s] = [a, b, n, 0]
            cost += n * (fee[a] + fee[b])
        rows.append({"date": d, "pnl": pnl, "cost": cost, "n": len(pos)})
    out = pl.DataFrame(rows).with_columns((pl.col("pnl") - pl.col("cost")).alias("r"))
    return out.with_columns(pl.lit(liq_n).alias("liq"))


def table(name: str, df: pl.DataFrame, venues: list[str], start=None) -> list[str]:
    if start:
        df = df.filter(pl.col("date") >= start)
    lines = [f"### {name} ({df['date'].min()} ~ {df['date'].max()})", "",
             "| 체결 | 최소보유 | 진입(연) | K | 연율 | 샤프 | MDD | 연 펀딩+가격 | 연 비용 | 평균 쌍 | 청산 |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    yearly = None
    for mode in ("taker", "maker"):
        for mh in (0, 7):
            for e in (0.10, 0.20):
                K = 10
                sim = simulate(df, venues, e, K, mode, mh)
                if start is None:
                    sim = sim.filter(pl.col("date") >= df["date"].min() + timedelta(days=8))
                p = perf(sim["r"])
                lines.append(f"| {mode} | {mh} | {e:.0%} | {K} | {p['ann']:+.1%} | {p['sharpe']:.1f} | {p['mdd']:+.1%} | "
                             f"{sim['pnl'].mean() * 365:+.1%} | {-sim['cost'].mean() * 365:+.1%} | {sim['n'].mean():.1f} | {sim['liq'][0]} |")
                if mode == "maker" and mh == 7 and e == 0.10:
                    yearly = sim.group_by(pl.col("date").dt.year().alias("y")).agg(((pl.col("r") + 1).product() - 1).alias("v")).sort("y")
    if yearly is not None and yearly.height > 1:
        lines += ["", "연도별(지정가, 최소보유 7일, 진입 10%): " + ", ".join(f"{a} {b:+.1%}" for a, b in yearly.iter_rows())]
    return lines + [""]


def main() -> None:
    md = ["# 펀딩 차익 현실 비용판 v1", "", __doc__ or "", ""]
    full = ["binance", "bybit", "spot"]
    md += table("전체 기간: 바이낸스 선물·현물 + 바이빗", load(full), full)
    allv = ["binance", "bybit", "okx", "bitget", "gate", "hyperliquid", "spot"]
    d_all = load(allv)
    start = d_all.filter(pl.col("m7_okx").is_not_null() & pl.col("m7_gate").is_not_null())["date"].min()
    md += table("최근: 6거래소 + 현물", d_all, allv, start)
    md += table("최근: 바이낸스 선물·현물 + 바이빗 (같은 구간 비교)", load(full), full, start)
    text = "\n".join(md)
    Path("results/xex_real_v1.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
