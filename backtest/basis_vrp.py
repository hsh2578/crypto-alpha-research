"""간이 백테스트 2종 — (1) 분기물 베이시스 캐시앤캐리  (2) 변동성 리스크 프리미엄(DVOL vs 이후 30일 실현변동성).
(1) 바이낸스 USDT-M 분기물(continuousKlines CURRENT/NEXT_QUARTER, 1d) 숏 + 바이낸스 현물 롱(패널 spot_close).
    보유 계약: 만기 전날까지 CURRENT, 만기 전날 종가에 NEXT 로 롤. 연율 베이시스 = (F/S−1)×365/잔존일 ≥ θ 일 때만 보유.
    비용: 다리당 0.08%(테이커+슬리피지), 진입·청산 2다리, 롤은 선물 2회. 자본 = 현물 1 + 선물 증거금 1/m.
(2) DVOL(30일 내재변동성 지수, 디리빗) vs 이후 30일 일간 로그수익 실현변동성. 30일마다 분산스왑 매도 근사:
    손익(자본 대비) = v × (IV² − RV²)/(2·IV) − v × 1(호가 비용 1 vol pt),  v = 자본의 0.5% / vol pt.
    실제 옵션(스트래들+델타헤지)은 감마 경로·호가·증거금 차이가 있어 '프리미엄 크기 확인용'.
실행: python -m backtest.basis_vrp → results/basis_vrp_v1.md"""
from __future__ import annotations

import math
from datetime import date, timedelta
from pathlib import Path

import polars as pl
import requests

from research.ic import perf

PANEL = "D:/crypto-data/panel/daily.parquet"
LEG = 0.0008
SPOT_LEG = 0.0013   # 바이낸스 현물 테이커 0.10% + 슬리피지 0.03% (현실 비용판)
VRP_COST = 2.5      # vol pt / 월: 왕복 호가 2 + 델타헤지 0.5 (현실 비용판)


def quarter_klines(pair: str, ctype: str) -> pl.DataFrame:
    out, start = [], 1_577_836_800_000
    while True:
        rows = requests.get("https://fapi.binance.com/fapi/v1/continuousKlines", timeout=20,
                            params={"pair": pair, "contractType": ctype, "interval": "1d", "startTime": start, "limit": 1500}).json()
        if not rows:
            break
        out += [(r[0], float(r[4])) for r in rows]
        if len(rows) < 1500:
            break
        start = rows[-1][0] + 86_400_000
    return (pl.DataFrame(out, schema={"ts": pl.Int64, ctype: pl.Float64}, orient="row")
              .with_columns(pl.from_epoch("ts", time_unit="ms").dt.date().alias("date")).drop("ts"))


def expiries(y0: int = 2019, y1: int = 2028) -> list[date]:
    ex = []
    for y in range(y0, y1):
        for m in (3, 6, 9, 12):
            d = (date(y, m + 1, 1) if m < 12 else date(y + 1, 1, 1)) - timedelta(days=1)
            ex.append(d - timedelta(days=(d.weekday() - 4) % 7))   # 마지막 금요일
    return ex


def basis(pair: str, theta: float, m: int) -> tuple[pl.DataFrame, dict]:
    q = quarter_klines(pair, "CURRENT_QUARTER").join(quarter_klines(pair, "NEXT_QUARTER"), on="date", how="left")
    s = pl.scan_parquet(PANEL).filter(pl.col("symbol") == pair).select("date", "spot_close").collect()
    df = q.join(s, on="date").drop_nulls(["spot_close", "CURRENT_QUARTER"]).sort("date")
    ex = expiries()
    rows, held, prev_c = [], False, None
    recs = df.to_dicts()
    for i in range(len(recs) - 1):
        t, n = recs[i], recs[i + 1]
        e = next(x for x in ex if x >= t["date"])
        roll = (n["date"] >= e)                       # 내일이 만기일 → 오늘 NEXT 로
        c = "NEXT" if roll else "CUR"
        f = t["NEXT_QUARTER"] if roll else t["CURRENT_QUARTER"]
        if f is None:
            continue
        exp = ex[ex.index(e) + 1] if roll else e
        ann = (f / t["spot_close"] - 1) * 365 / max((exp - t["date"]).days, 1)
        want = ann >= theta
        cost = 0.0
        if want and not held:
            cost += SPOT_LEG + LEG
        if held and not want:
            cost += SPOT_LEG + LEG
        if held and want and prev_c == "CUR" and c == "NEXT":
            cost += 2 * LEG
        held, prev_c = want, c
        pnl = (n["spot_close"] / t["spot_close"] - 1) - (n["CURRENT_QUARTER"] / f - 1) if held else 0.0
        rows.append({"date": t["date"], "r": (pnl - cost) / (1 + 1.5 / m), "on": held, "ann": ann})
    out = pl.DataFrame(rows)
    return out, perf(out["r"])


def vrp(coin: str, sym: str, size: float = 0.005) -> pl.DataFrame:
    iv = (pl.read_parquet(f"D:/crypto-data/raw/deribit_dvol_1d/symbol={coin}.parquet")
            .with_columns(pl.from_epoch("ts", time_unit="ms").dt.date().alias("date")).select("date", pl.col("close").alias("iv")))
    px = (pl.scan_parquet(PANEL).filter(pl.col("symbol") == sym).select("date", "close").collect().sort("date")
            .with_columns((pl.col("close") / pl.col("close").shift(1)).log().alias("lr")))
    lr = px["lr"].to_list()
    rv = [None] * len(lr)
    for i in range(len(lr) - 30):
        w = [x for x in lr[i + 1:i + 31] if x is not None]
        if len(w) >= 25:
            mu = sum(w) / len(w)
            rv[i] = math.sqrt(sum((x - mu) ** 2 for x in w) / (len(w) - 1) * 365) * 100
    px = px.with_columns(pl.Series("rv", rv, dtype=pl.Float64))
    d = iv.join(px.select("date", "rv"), on="date").drop_nulls().sort("date")
    return d.gather_every(30).with_columns(
        (size * ((pl.col("iv") ** 2 - pl.col("rv") ** 2) / (2 * pl.col("iv")) - VRP_COST)).alias("r"))


def main() -> None:
    md = ["# 분기 베이시스 · 변동성 프리미엄 v1", "", __doc__ or "", "", "## (1) 분기물 캐시앤캐리", "",
          "| 페어 | 진입 θ(연) | m | 연율 | 샤프 | MDD | 보유 비율 | 평균 연율 베이시스 |", "|---|---|---|---|---|---|---|---|"]
    yr = []
    for pair in ("BTCUSDT", "ETHUSDT"):
        for th in (0.0, 0.05, 0.10):
            for m in (1, 3):
                d, p = basis(pair, th, m)
                md.append(f"| {pair} | {th:.0%} | {m} | {p['ann']:+.1%} | {p['sharpe']:.2f} | {p['mdd']:+.1%} | "
                          f"{d['on'].mean():.0%} | {d['ann'].mean():+.1%} |")
                if th == 0.05 and m == 3:
                    yr.append((pair, d.group_by(pl.col("date").dt.year().alias("y")).agg(((pl.col("r") + 1).product() - 1).alias("v")).sort("y")))
    md += ["", "연도별(θ 5%, m 3):", ""]
    for pair, y in yr:
        md.append(f"- {pair}: " + ", ".join(f"{a} {b:+.1%}" for a, b in y.iter_rows()))
    md += ["", "## (2) 변동성 리스크 프리미엄 (30일마다 1회)", "",
           "| 코인 | 기간 | 횟수 | IV−RV 평균(vol pt) | IV>RV 비율 | 최악 IV−RV | 연율 | 샤프 | MDD | 최악 월 |", "|---|---|---|---|---|---|---|---|---|---|"]
    for coin, sym, size in (("BTC", "BTCUSDT", 0.005), ("BTC 절반", "BTCUSDT", 0.0025), ("ETH", "ETHUSDT", 0.005)):
        d = vrp(coin.split()[0], sym, size)
        sp = d["iv"] - d["rv"]
        eq = (1 + d["r"]).cum_prod()
        n_years = (d["date"].max() - d["date"].min()).days / 365
        ann = eq[-1] ** (1 / n_years) - 1
        sh = d["r"].mean() / d["r"].std() * math.sqrt(365 / 30)
        md.append(f"| {coin} | {d['date'].min()}~{d['date'].max()} | {d.height} | {sp.mean():+.1f} | {(sp > 0).mean():.0%} | "
                  f"{sp.min():+.1f} | {ann:+.1%} | {sh:.2f} | {(eq / eq.cum_max() - 1).min():+.1%} | {d['r'].min():+.1%} |")
        md.append("")
        md.append(f"{coin} 연도별: " + ", ".join(f"{a} {b:+.1%}" for a, b in
                  d.group_by(pl.col("date").dt.year().alias("y")).agg(((pl.col("r") + 1).product() - 1).alias("v")).sort("y").iter_rows()))
        md.append("")
    text = "\n".join(md)
    Path("results/basis_vrp_v2_realcost.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
