"""거래소를 넓히면 기회가 생기나 — 여러 거래소 USDT 무기한 최우선 호가를 5초마다 동시에 받아 바이낸스와 비교한다.
수집: ccxt 공개 API fetch_tickers (키 불필요). 각 스냅샷의 거래소 시각과 받은 시각을 함께 저장.
분석(--analyze): 실제 체결 가능한 차이 g = 상대 매수호가/바이낸스 매도호가 − 1 (반대 방향 대칭)에서
  쌍별 세션 중앙 괴리를 뺀 값이 왕복 비용(테이커 양쪽 2회 ≈ 21~25bp)을 넘는 경우를 세고, 연속 스냅샷으로 지속 시간을 본다.
  REST 시세는 수백 ms~수 초 늦을 수 있어 '5초 이상 지속되는 큰 차이'만 의미 있게 본다.
실행: python -m research.xex_wide 30   (30분 수집) → D:/crypto-data/raw/xex_wide/*.parquet
      python -m research.xex_wide --analyze → results/xex_wide_v1.md"""
from __future__ import annotations

import asyncio
import sys
import time
from pathlib import Path

import polars as pl

OUT = Path("D:/crypto-data/raw/xex_wide")
IDS = ["binanceusdm", "bybit", "okx", "bitget", "gate", "mexc", "kucoinfutures", "htx", "bingx", "bitmart",
       "lbank", "phemex", "coinex", "xt", "whitebit", "hyperliquid", "blofin", "woo", "ascendex", "bitunix", "toobit", "weex"]
TAKER = 6.0          # 상대 거래소 테이커 가정(bp) — 소형 거래소는 대개 5~6bp
HUB_T = 5.0


async def make(eid: str):
    import ccxt.async_support as ca
    if not hasattr(ca, eid):
        return None
    ex = getattr(ca, eid)({"enableRateLimit": True, "options": {"defaultType": "swap"}})
    try:
        await ex.load_markets()
        syms = [s for s, m in ex.markets.items() if m.get("swap") and m.get("linear") and m.get("quote") == "USDT" and m.get("settle") == "USDT" and m.get("active", True)]
        return (ex, syms) if syms else None
    except Exception as e:
        print("skip", eid, type(e).__name__, str(e)[:80], flush=True)
        await ex.close()
        return None


async def snap(ex, syms):
    try:
        t = await ex.fetch_tickers(syms if len(syms) < 400 and ex.id not in ("binanceusdm", "bybit", "okx", "gate", "mexc", "bitget") else None)
    except Exception as e:
        return ex.id, [], str(e)[:80]
    now = int(time.time() * 1000)
    rows = []
    for s, v in t.items():
        if s in syms and v.get("bid") and v.get("ask"):
            rows.append({"ex": ex.id, "sym": s.split("/")[0], "bid": float(v["bid"]), "ask": float(v["ask"]),
                         "ts_ex": v.get("timestamp") or now, "ts": now, "qv": float(v.get("quoteVolume") or 0)})
    return ex.id, rows, None


async def collect(minutes: float) -> None:
    made = [m for m in await asyncio.gather(*(make(e) for e in IDS)) if m]
    print("exchanges:", [ex.id for ex, _ in made], flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    end, k, buf = time.time() + minutes * 60, 0, []
    while time.time() < end:
        t0 = time.time()
        res = await asyncio.gather(*(snap(ex, s) for ex, s in made))
        for eid, rows, err in res:
            for r in rows:
                r["k"] = k
            buf += rows
            if err and k % 12 == 0:
                print("err", eid, err, flush=True)
        k += 1
        if k % 60 == 0:
            pl.DataFrame(buf).write_parquet(OUT / f"snap_{int(t0)}.parquet"); buf = []
            print(time.strftime("%H:%M:%S"), "snap", k, flush=True)
        await asyncio.sleep(max(0, 5 - (time.time() - t0)))
    if buf:
        pl.DataFrame(buf).write_parquet(OUT / f"snap_{int(time.time())}.parquet")
    await asyncio.gather(*(ex.close() for ex, _ in made))


def analyze() -> None:
    d = pl.read_parquet(OUT / "snap_*.parquet")
    import os; HUB = os.environ.get("XW_HUB", "binanceusdm")
    hub = d.filter(pl.col("ex") == HUB).select("k", "sym", pl.col("bid").alias("hb"), pl.col("ask").alias("ha"), pl.col("qv").alias("hqv"))
    x = d.filter(pl.col("ex") != HUB).join(hub, on=["k", "sym"])
    x = x.with_columns(((pl.col("bid") + pl.col("ask")) / (pl.col("hb") + pl.col("ha")) - 1).alias("mid_gap"))
    med = x.group_by("ex", "sym").agg(pl.col("mid_gap").median().alias("med"), pl.len().alias("n"))
    x = x.join(med.filter((pl.col("med").abs() < 0.05) & (pl.col("n") >= 30)), on=["ex", "sym"])   # 다른 코인·단위 배수 제외
    cost = 2 * (TAKER + HUB_T) / 1e4
    x = x.with_columns(((pl.col("bid") / pl.col("ha") - 1) - pl.col("med")).alias("up"),       # 상대 매도·바이낸스 매수
                       ((pl.col("hb") / pl.col("ask") - 1) + pl.col("med")).alias("dn"))       # 상대 매수·바이낸스 매도
    x = x.with_columns(pl.max_horizontal("up", "dn").alias("edge")).with_columns(((pl.col("edge") - cost) * 1e4).alias("net_bp"))
    opp = x.filter(pl.col("net_bp") > 0).sort("ex", "sym", "k")
    # 지속: 같은 쌍에서 연속 스냅샷(k 연속) 묶음
    opp = opp.with_columns((pl.col("k").diff().over("ex", "sym").fill_null(99) != 1).cum_sum().over("ex", "sym").alias("run"))
    runs = opp.group_by("ex", "sym", "run").agg(pl.len().alias("snaps"), pl.col("net_bp").max().alias("max_bp"),
                                                 pl.col("net_bp").median().alias("med_bp"), pl.col("qv").first(), pl.col("hqv").first())
    tot = x.group_by("ex").agg(pl.col("sym").n_unique().alias("coins"), pl.col("k").n_unique().alias("snaps"))
    by = runs.group_by("ex").agg(pl.len().alias("events"), (pl.col("snaps") >= 2).sum().alias("ge5s"), (pl.col("snaps") >= 6).sum().alias("ge30s"),
                                 pl.col("med_bp").median().alias("med_net_bp"), pl.col("sym").n_unique().alias("coins_with_opp"))
    tab = tot.join(by, on="ex", how="left").fill_null(0).sort("ge5s", descending=True)
    top = runs.filter(pl.col("snaps") >= 2).sort("snaps", descending=True).head(25)
    md = ["# 거래소 확장 탐침 v1", "", __doc__ or "", "", f"스냅샷 {d['k'].n_unique()}회(5초 간격), 거래소 {d['ex'].n_unique()}곳, 왕복 비용 가정 {cost*1e4:.0f}bp", "",
          "## 거래소별 (비용 넘는 차이 사건)", "", "| 거래소 | 비교 코인 | 사건 | 5초 이상 | 30초 이상 | 사건 순차익 중앙(bp) | 기회 코인 수 |", "|---|---|---|---|---|---|---|"]
    for r in tab.iter_rows(named=True):
        md.append(f"| {r['ex']} | {r['coins']} | {r['events']} | {r['ge5s']} | {r['ge30s']} | {r['med_net_bp']:.1f} | {r['coins_with_opp']} |")
    md += ["", "## 오래 지속된 사건 상위 (5초 이상)", "", "| 거래소 | 코인 | 지속(스냅샷×5초) | 최대 순차익 bp | 중앙 bp | 상대 24h 거래대금 $ | 바이낸스 24h $ |", "|---|---|---|---|---|---|---|"]
    for r in top.iter_rows(named=True):
        md.append(f"| {r['ex']} | {r['sym']} | {r['snaps']} | {r['max_bp']:.0f} | {r['med_bp']:.0f} | {r['qv']:,.0f} | {r['hqv']:,.0f} |")
    Path("results/xex_wide_v1.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    if "--analyze" in sys.argv:
        analyze()
    else:
        asyncio.run(collect(float(sys.argv[1]) if len(sys.argv) > 1 else 30))
