"""시장중립 북 — 현실 비용 엔진. 신호·구성은 backtest/xs_book 과 동일(load·build 재사용).
비용 (주문 1건, 주문금액 q = |Δ비중| × 트랜치 자본):
  수수료   바이낸스 USDⓈ-M 테이커 0.05% (시장가 가정, BNB 할인 미적용)
  스프레드 반쪽 2bp (실측 WS 스프레드 중앙 1.4bp·90% 3.8bp 의 보수 쪽)
  충격     max(① 1% 호가 깊이 선형 소진 0.5×q/깊이×1%, ② 제곱근 법칙 일변동성×√(q/30일 평균 거래대금)), 상한 5%
  손절     1분봉에서 손절선을 처음 넘은 분의 고가 × (1+반쪽 스프레드) + 수수료 (1분봉 없으면 손절선 +5%)
  상폐·공백 마지막 종가, 슬리피지 2배 + 수수료
  드리프트 리밸런싱 사이 비중은 가격 따라 변동, 회전율은 드리프트 비중 기준
  펀딩     실제 일 펀딩 합계(롱 지급·숏 수취, 음수면 반대)
미반영: 원화↔USDT 환전·출금 수수료(1회성), 세금, 거래소 장애·청산 연쇄, 유휴 USDT 이자(0으로 둠).
실행: python -m backtest.xs_real → results/xs_real_v1.md"""
from __future__ import annotations

import math
import os
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import polars as pl

from backtest.xs_book import LEV_MAX, N, STOP, VOL_T, build, load, stats

FEE, HS, IMP_CAP = 0.0005, 0.0002, 0.05
M1 = Path("D:/crypto-data/raw/um_klines_1m")
# 리밸런싱 주문 집행: taker(기본, 시장가) | limit(최우선 호가 지정가 5분 → 미체결분 시장가).
# limit 비용은 research/ob_exec.py(L1 틱 백테스트, results/ob_exec_v1.md) 측정값을 보수적으로 옮김:
#   체결률 90%(측정 90~92%), 체결분 = 메이커 0.02%(스프레드 이득 0으로 둠),
#   미체결분 = 테이커 + 충격 + 5분 동안 달아난 가격(일변동성/√288 × 1.0, 측정 역산 ≈0.6).  손절·상폐 청산은 항상 시장가.
EXEC = os.environ.get("XS_EXEC", "taker")
MAKER, FILL, CHASE_K = 0.0002, float(os.environ.get("XS_FILL", "0.9")), 1.0


def order_cost(r: dict, q: float) -> float:
    """리밸런싱 주문 1건의 비용률(명목 대비)."""
    if EXEC == "taker":
        return FEE + slip(r, q)
    chase = (r.get("vol") or 1.0) / math.sqrt(365) / math.sqrt(288) * CHASE_K
    return FILL * MAKER + (1 - FILL) * (FEE + slip(r, q) + chase)


def slip(r: dict, q: float) -> float:
    if q <= 0:
        return 0.0
    sig = (r.get("vol") or 1.0) / math.sqrt(365)
    imp = sig * math.sqrt(q / r["adv"]) if r.get("adv") else IMP_CAP
    if r.get("depth1"):
        imp = max(imp, 0.5 * q / r["depth1"] * 0.01)
    return HS + min(imp, IMP_CAP)


@lru_cache(maxsize=None)
def _minute(sym: str, day: date) -> pl.DataFrame | None:
    f = M1 / f"symbol={sym}" / f"year={day.year}" / f"month={day.month:02d}.parquet"
    if not f.exists():
        return None
    return (pl.read_parquet(f, columns=["ts", "high"]).with_columns(pl.from_epoch("ts", time_unit="ms").dt.date().alias("dd"))
              .filter(pl.col("dd") == day).sort("ts"))


def stop_px(sym: str, d: date, lvl: float) -> float:
    x = _minute(sym, d + timedelta(days=1))
    if x is None:
        return lvl * 1.05
    hit = x.filter(pl.col("high") >= lvl)
    return (hit["high"][0] if hit.height else lvl * 1.05) * (1 + HS)


def simulate(sc: pl.DataFrame, pp: pl.DataFrame, capital: float = 1e5, wd: int = 0, start=date(2021, 4, 1), end=None,
             stop_sched: dict | None = None, orders: list | None = None) -> pl.DataFrame:
    """stop_sched: {연도: 손절 수준 또는 None(손절 없음)} — 없으면 STOP 고정. orders: 주어지면 주문 1건마다 dict 추가."""
    days = pp.filter((pl.col("date") >= start) & ((pl.col("date") < end) if end else pl.lit(True)))
    by = {d: {r["symbol"]: r for r in g.iter_rows(named=True)} for (d,), g in days.group_by("date")}
    w: dict[str, float] = {}
    entry: dict[str, float] = {}
    hist: list[float] = []
    k, eq = 1.0, capital
    rows = []
    for d in sorted(by):
        info = by[d]
        c = 0.0
        if wd is None or d.weekday() == wd:   # wd=None → 매일 리밸런싱
            nw = build(sc, pp, d, True, True, N)
            if nw:
                if len(hist) >= 40:
                    rv = pl.Series(hist[-60:]).std() * math.sqrt(365)
                    k = min(LEV_MAX, VOL_T / rv) if rv > 0 else 1.0
                nw = {s: v * k for s, v in nw.items()}
                for s in set(nw) | set(w):
                    dw = abs(nw.get(s, 0.0) - w.get(s, 0.0))
                    r = info.get(s)
                    if dw and r:
                        c += dw * order_cost(r, dw * eq)
                        if orders is not None:
                            orders.append({"date": d, "wd": wd, "symbol": s, "kind": "rebal", "side": 1 if nw.get(s, 0.0) > w.get(s, 0.0) else -1,
                                           "usd": dw * eq, "w_old": w.get(s, 0.0), "w_new": nw.get(s, 0.0), "vol": r.get("vol"),
                                           "adv": r.get("adv"), "depth1": r.get("depth1"), "ret_d": r.get("ret"), "close": r["close"]})
                for s in nw:
                    if s not in w or (w[s] > 0) != (nw[s] > 0):
                        entry[s] = info[s]["close"]
                w = nw
        pnl, moves, fund = 0.0, {}, 0.0
        for s in list(w):
            r = info.get(s)
            sl = stop_sched.get(d.year, STOP) if stop_sched is not None else STOP
            lvl = entry[s] * (1 + sl) if sl is not None else float("inf")
            # 손절 검사를 결측 검사보다 먼저: 숏 종목이 >1000% 급등해 수익률이 결측이어도 손절 손실은 반영(11/21 리뷰)
            if r is not None and w[s] < 0 and r["cont"] and r["h_next"] is not None and r["h_next"] >= lvl:
                px = max(stop_px(s, d, lvl), r["close"])
                pnl += w[s] * (px / r["close"] - 1)
                c += abs(w[s]) * FEE
                if orders is not None:
                    orders.append({"date": d, "wd": wd, "symbol": s, "kind": "stop", "side": 1, "usd": abs(w[s]) * eq, "w_old": w[s], "w_new": 0.0,
                                   "vol": r.get("vol"), "adv": r.get("adv"), "depth1": r.get("depth1"), "ret_d": r.get("ret"), "close": r["close"]})
                del w[s]
                continue
            if r is None or r["r_next"] is None or not r["cont"]:
                if r:
                    c += abs(w[s]) * (FEE + 2 * slip(r, abs(w[s]) * eq))
                del w[s]
                continue
            pnl += w[s] * (r["r_next"] - r["f_next"])
            fund -= w[s] * r["f_next"]
            moves[s] = r["r_next"]
        net = pnl - c
        for s, m in moves.items():                     # 드리프트: 보유 명목이 가격 따라 변하고 자본도 변함
            w[s] = w[s] * (1 + m) / (1 + net)
        eq *= 1 + net
        hist.append(pnl / k if k else pnl)
        rows.append({"date": d, "r": net, "cost": c, "fund": fund, "gross": sum(abs(v) for v in w.values())})
    return pl.DataFrame(rows)


def tranche(sc, pp, capital, **kw):
    runs = [simulate(sc, pp, capital / 7, w, **kw).select("date", pl.col("r").alias(f"r{w}"), pl.col("cost").alias(f"c{w}"), pl.col("gross").alias(f"g{w}"), pl.col("fund").alias(f"f{w}"))
            for w in range(7)]
    df = runs[0]
    for x in runs[1:]:
        df = df.join(x, on="date")
    return df.select("date", pl.mean_horizontal([f"r{w}" for w in range(7)]).alias("r"),
                     pl.mean_horizontal([f"c{w}" for w in range(7)]).alias("cost"), pl.mean_horizontal([f"g{w}" for w in range(7)]).alias("gross"), pl.mean_horizontal([f"f{w}" for w in range(7)]).alias("fund"))


def main() -> None:
    pp, sigs = load()
    btc = pp.filter(pl.col("symbol") == "BTCUSDT").select("date", pl.col("r_next").alias("btc"))
    md = ["# 시장중립 북 — 현실 비용 v1", "", __doc__ or "", "", "형식: 구간: 연율 / 샤프 / MDD", ""]
    for sig in ("저변동+펀딩", "저변동만"):
        for cap in (1e5, 1e6):
            out = tranche(sigs[sig], pp, cap)
            out.write_parquet(f"results/xs_real_{sig}_{int(cap)}.parquet")
            st = stats(out, btc)
            md += [f"## {sig} — 자본 ${cap:,.0f} (7요일 분할)", ""] + [f"- {l}" for l in st] + [""]
            print(sig, cap, st[0], st[1], st[2], st[-1], flush=True)
    Path("results/xs_real_v1.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
