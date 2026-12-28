"""2군 거래소 초 단위 기회 확인 — 웹소켓 최우선 호가(잔량 포함)를 5개 거래소 × 고변동 코인으로 동시 수집하고 분석한다.
수집: ccxt.pro watch_order_book(limit 5). (거래소·코인)별 200ms 에 한 번만 기록. 수신 시각(ts)과 거래소 시각(ts_ex) 저장.
분석(--analyze HUB): 실제 체결 가능한 차이(상대 매수호가/기준 매도호가 − 1, 반대 방향 대칭)에서 쌍별 중앙 괴리를 빼고
  왕복 테이커 비용을 넘는 구간을 찾는다. 체결 가능 금액 = 두 최우선 잔량 중 작은 쪽($). 1초 격자로 정렬(각 거래소 마지막 호가,
  2초 넘게 갱신 없으면 낡은 값으로 제외). 지속 ≥ 2·5·30초, 잔량 ≥ $500 인 사건을 센다.
실행: python -m research.xex_ws 180   (180분) / python -m research.xex_ws --analyze binanceusdm"""
from __future__ import annotations

import asyncio
import os
import sys
import time
from pathlib import Path

import polars as pl

OUT = Path("D:/crypto-data/raw/xex_ws")
EXS = ["binanceusdm", "bybit", "gate", "mexc", "xt"]
COINS = ("BTC ETH SOL WLFI ZEC XRP O EVAA TRUMP HYPE XMR ONDO BTW OP NEAR ACE DOGE AKE MMT WIF PORTAL PIEVERSE FARTCOIN "
         "LAB SUI ENA IDOL ADA LINK MNT ELSA PARTI INIT CFG THE UNI ANT WLD ARIA").split()
TAKER = {"binanceusdm": 5.0, "bybit": 5.5, "gate": 5.0, "mexc": 2.0, "xt": 4.0}   # bp, VIP0 가정(실험 전 공식 확인 필요)
BUF: list[dict] = []


async def watch(ex, sym: str, cs: float):
    last = 0.0
    while True:
        try:
            ob = await ex.watch_order_book(sym, {"bybit": 1}.get(ex.id, 5))
        except Exception as e:
            print("err", ex.id, sym, type(e).__name__, str(e)[:60], flush=True)
            await asyncio.sleep(10); continue
        now = time.time()
        if now - last < 0.2 or not ob["bids"] or not ob["asks"]:
            continue
        last = now
        b, a = ob["bids"][0], ob["asks"][0]
        BUF.append({"ex": ex.id, "sym": sym.split("/")[0], "ts": int(now * 1000), "ts_ex": ob.get("timestamp") or 0,
                    "bid": float(b[0]), "bsz": float(b[1]) * cs, "ask": float(a[0]), "asz": float(a[1]) * cs})


async def collect(minutes: float) -> None:
    import ccxt.pro as cp
    OUT.mkdir(parents=True, exist_ok=True)
    tasks, exs = [], []
    for eid in EXS:
        ex = getattr(cp, eid)({"enableRateLimit": True, "options": {"defaultType": "swap"}})
        try:
            await ex.load_markets()
        except Exception as e:
            print("skip", eid, e, flush=True); await ex.close(); continue
        exs.append(ex)
        n = 0
        for c in COINS:
            s = f"{c}/USDT:USDT"
            if s in ex.markets and ex.markets[s].get("active", True):
                tasks.append(asyncio.create_task(watch(ex, s, float(ex.markets[s].get("contractSize") or 1))))
                n += 1
        print(eid, n, "symbols", flush=True)
    end = time.time() + minutes * 60
    while time.time() < end:
        await asyncio.sleep(60)
        if BUF:
            rows = BUF[:]; BUF.clear()
            pl.DataFrame(rows).write_parquet(OUT / f"ob_{int(time.time())}.parquet")
            print(time.strftime("%H:%M:%S"), len(rows), flush=True)
    for t in tasks:
        t.cancel()
    await asyncio.gather(*(ex.close() for ex in exs), return_exceptions=True)


def analyze(hub: str) -> None:
    d = pl.read_parquet(OUT / "ob_*.parquet").with_columns((pl.col("ts") // 1000).alias("s"))
    # 1초 격자: 각 (ex,sym) 의 그 초 마지막 호가, 2초 넘게 갱신 없으면 제외
    g = d.sort("ts").group_by("ex", "sym", "s").agg(pl.all().last())
    secs = pl.DataFrame({"s": range(int(g["s"].min()), int(g["s"].max()) + 1)})
    grid = []
    for (ex, sym), part in g.group_by("ex", "sym"):
        p = secs.join(part.drop("ex", "sym"), on="s", how="left").with_columns(pl.col("ts").forward_fill().alias("ts_ff"),
                                                                               pl.exclude("s", "ts").forward_fill())
        p = p.filter((pl.col("s") * 1000 - pl.col("ts_ff")) <= 2000).with_columns(pl.lit(ex).alias("ex"), pl.lit(sym).alias("sym"))
        grid.append(p.drop("ts", "ts_ff", "ts_ex"))
    G = pl.concat(grid)
    H = G.filter(pl.col("ex") == hub).select("s", "sym", pl.col("bid").alias("hb"), pl.col("bsz").alias("hbs"), pl.col("ask").alias("ha"), pl.col("asz").alias("has"))
    X = G.filter(pl.col("ex") != hub).join(H, on=["s", "sym"])
    X = X.with_columns(((pl.col("bid") + pl.col("ask")) / (pl.col("hb") + pl.col("ha")) - 1).alias("mg"))
    X = X.join(X.group_by("ex", "sym").agg(pl.col("mg").median().alias("med")), on=["ex", "sym"]).filter(pl.col("med").abs() < 0.05)
    X = X.with_columns(pl.col("ex").replace_strict(TAKER, default=6.0).alias("tx"))
    cost = (2 * (pl.col("tx") + TAKER.get(hub, 5.0))) / 1e4
    up = (pl.col("bid") / pl.col("ha") - 1) - pl.col("med") - cost                  # 상대 매도 + 기준 매수
    dn = (pl.col("hb") / pl.col("ask") - 1) + pl.col("med") - cost                  # 상대 매수 + 기준 매도
    X = X.with_columns((up * 1e4).alias("up"), (dn * 1e4).alias("dn"),
                       (pl.min_horizontal(pl.col("bsz") * pl.col("bid"), pl.col("has") * pl.col("ha"))).alias("usd_up"),
                       (pl.min_horizontal(pl.col("asz") * pl.col("ask"), pl.col("hbs") * pl.col("hb"))).alias("usd_dn"))
    X = X.with_columns(pl.when(pl.col("up") > pl.col("dn")).then(pl.col("up")).otherwise(pl.col("dn")).alias("net"),
                       pl.when(pl.col("up") > pl.col("dn")).then(pl.col("usd_up")).otherwise(pl.col("usd_dn")).alias("usd"))
    O = X.filter((pl.col("net") > 0) & (pl.col("usd") >= 500)).sort("ex", "sym", "s")
    O = O.with_columns((pl.col("s").diff().over("ex", "sym").fill_null(99) != 1).cum_sum().over("ex", "sym").alias("run"))
    R = O.group_by("ex", "sym", "run").agg(pl.len().alias("sec"), pl.col("net").median().alias("net_med"), pl.col("net").max().alias("net_max"),
                                           pl.col("usd").median().alias("usd_med"), pl.col("s").first().alias("t0"))
    hours = (G["s"].max() - G["s"].min()) / 3600
    tab = X.group_by("ex").agg(pl.col("sym").n_unique().alias("coins")).join(
        R.group_by("ex").agg(pl.len().alias("ev"), (pl.col("sec") >= 2).sum().alias("ge2"), (pl.col("sec") >= 5).sum().alias("ge5"),
                             (pl.col("sec") >= 30).sum().alias("ge30"),
                             (pl.col("net_med") * pl.col("usd_med").clip(upper_bound=5000) * (pl.col("sec") >= 2)).sum().alias("pot_usd")), on="ex", how="left").fill_null(0)
    bysym = R.filter(pl.col("sec") >= 2).group_by("ex", "sym").agg(pl.len().alias("ev"), pl.col("sec").median().alias("sec_med"),
                                                                   pl.col("net_med").median().alias("net"), pl.col("usd_med").median().alias("usd")).sort("ev", descending=True).head(30)
    md = ["# 2군 거래소 초 단위 기회 v1 (웹소켓 호가)", "", __doc__ or "", "", f"기준 {hub}, 수집 {hours:.1f}시간, 코인 {G['sym'].n_unique()}개", "",
          "| 거래소 | 비교 코인 | 사건(≥1초) | ≥2초 | ≥5초 | ≥30초 | 잠재 손익 $ (≥2초 사건 × 순차익 × min(잔량,$5k)/1e4) |", "|---|---|---|---|---|---|---|"]
    for r in tab.sort("ge2", descending=True).iter_rows(named=True):
        md.append(f"| {r['ex']} | {r['coins']} | {r['ev']} | {r['ge2']} | {r['ge5']} | {r['ge30']} | {r['pot_usd'] / 1e4:,.0f} |")
    md += ["", "## 코인별 (≥2초 사건)", "", "| 거래소 | 코인 | 사건 | 지속 중앙(초) | 순차익 중앙 bp | 잔량 중앙 $ |", "|---|---|---|---|---|---|"]
    for r in bysym.iter_rows(named=True):
        md.append(f"| {r['ex']} | {r['sym']} | {r['ev']} | {r['sec_med']:.0f} | {r['net']:.1f} | {r['usd']:,.0f} |")
    Path(f"results/xex_ws_{hub}_v1.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    if "--analyze" in sys.argv:
        analyze(sys.argv[-1] if sys.argv[-1] != "--analyze" else "binanceusdm")
    else:
        asyncio.run(collect(float(sys.argv[1]) if len(sys.argv) > 1 else 180))
