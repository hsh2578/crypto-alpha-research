"""호가 집행 백테스트 v1 — 같은 물량을 15분 창 안에서 사거나 팔 때 집행 방식별 비용.
데이터: research.ob_fetch 가 만든 L1 틱(bookTicker) + 체결 틱(aggTrades), 2023-09·2024-03, 롱 10·숏 10 종목, 3시간마다 15분 창.
사건: 창 시작 t0 마다 매수·매도 × 주문 $2k/$10k/$50k.
비용 = 도착 시점 중간가 대비 implementation shortfall(bp, 양수 = 비용) + 수수료(테이커 5bp, 메이커 2bp).
방식:
  MKT        t0 에 시장가.
  TWAP5      t0, +60, …, +240초 5등분 시장가.
  LMT{T}     t0 의 최우선 매수(매도)호가에 지정가. 내 앞 대기물량 = 그 시점 최우선 잔량. 이후 그 가격의 반대 체결이
             대기물량을 먼저 소진한 뒤 나를 채움, 그 가격을 넘어선 체결이 나오면 남은 물량 전부 체결. T초 뒤 남은 물량은 시장가.
             (앞 대기물량의 취소는 무시 → 체결을 보수적으로 잡음. 내 주문이 시장에 주는 영향 없음.)
  IMB{θ}     t0 의 최우선 잔량 불균형이 내 방향으로 불리하면(매수: (bq−aq)/(bq+aq) > θ) MKT, 아니면 LMT60.
시장가 체결: 최우선 잔량까지는 최우선가, 넘는 부분은 '다음 호가마다 최우선과 같은 수량이 1틱 간격'으로 쌓였다고 가정(L1 만 있음).
실행: python -m research.ob_exec → results/ob_exec_v1.md (+ results/ob_exec_events.parquet)"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import polars as pl

from collectors.common import data_dir
from research.ob_fetch import LONG, SHORT, WIN_MIN

TAKER, MAKER = 5e-4, 2e-4
SIZES = [2_000, 10_000, 50_000]
SRC = data_dir() / "raw/ob_windows"


def walk(best_px: float, best_q: float, tick: float, q: float, side: int, lvl_q: float | None = None) -> float:
    """시장가 평균 체결가. side +1 매수(매도호가를 위로), −1 매도.
    최우선 다음 단계마다 lvl_q(기본 best_q, 실제로는 그날 최우선 잔량 중앙값)가 1틱 간격으로 있다고 가정."""
    lvl_q = lvl_q or best_q
    if q <= best_q or lvl_q <= 0:
        return best_px
    full, rem = divmod(q - best_q, lvl_q)
    n = int(full)
    cost = best_q * best_px + lvl_q * (n * best_px + side * tick * n * (n + 1) / 2) + rem * (best_px + side * tick * (n + 1))
    return cost / q


class Book:
    def __init__(self, b: pl.DataFrame):
        self.ts = b["ts"].to_numpy()
        self.bp, self.bq, self.ap, self.aq = (b[c].to_numpy() for c in ("bp", "bq", "ap", "aq"))
        ps = np.unique(np.concatenate([self.bp, self.ap]))
        d = np.diff(ps)
        self.tick = float(d[d > 0].min()) if len(d) else 0.0
        self.mbq, self.maq = float(np.median(self.bq)), float(np.median(self.aq))

    def at(self, t: int) -> int:
        return max(int(np.searchsorted(self.ts, t, side="right")) - 1, 0)

    def mkt(self, t: int, q: float, side: int) -> float:
        i = self.at(t)
        if side > 0:
            return walk(self.ap[i], self.aq[i], self.tick, q, 1, self.maq)
        return walk(self.bp[i], self.bq[i], self.tick, q, -1, self.mbq)


def passive(px: float, ahead: float, q: float, side: int, tr_ts, tr_px, tr_q, tr_bm, t0: int, t1: int) -> list[tuple[float, float]]:
    """지정가 체결 [(수량, 가격)]. 매수 지정가는 매도 주도 체결(bm=True)에 맞는다."""
    fills, left = [], q
    lo, hi = np.searchsorted(tr_ts, t0, side="right"), np.searchsorted(tr_ts, t1, side="right")
    for k in range(lo, hi):
        if left <= 0:
            break
        if bool(tr_bm[k]) != (side > 0):           # 내 반대편 주도 체결만
            continue
        p = tr_px[k]
        through = p < px if side > 0 else p > px
        if through:
            fills.append((left, px)); left = 0
        elif p == px:
            take = tr_q[k] - ahead
            ahead = max(ahead - tr_q[k], 0.0)
            if take > 0:
                f = min(take, left); fills.append((f, px)); left -= f
    return fills


def run_event(bk: Book, tr, t0: int, usd: float, side: int) -> dict:
    # 창 시작 뒤 첫 호가를 도착 시점으로(그 전 행은 3시간 전 창의 마지막 호가라 쓰면 안 됨)
    i0 = min(int(np.searchsorted(bk.ts, t0, side="left")), len(bk.ts) - 1)
    t0 = int(bk.ts[i0])
    mid = (bk.bp[i0] + bk.ap[i0]) / 2
    q = usd / mid
    sgn = side
    def cost(fills_maker, fills_taker):   # bp
        qt = sum(f for f, _ in fills_maker) + sum(f for f, _ in fills_taker)
        val = sum(f * p for f, p in fills_maker + fills_taker)
        fee = sum(f * p for f, p in fills_maker) * MAKER + sum(f * p for f, p in fills_taker) * TAKER
        return (sgn * (val / qt / mid - 1) + fee / val) * 1e4
    out = {"spread_bp": (bk.ap[i0] - bk.bp[i0]) / mid * 1e4, "best_usd": (bk.aq[i0] if side > 0 else bk.bq[i0]) * mid,
           "imb": (bk.bq[i0] - bk.aq[i0]) / (bk.bq[i0] + bk.aq[i0])}
    out["MKT"] = cost([], [(q, bk.mkt(t0, q, side))])
    out["TWAP5"] = cost([], [(q / 5, bk.mkt(t0 + 60_000 * k, q / 5, side)) for k in range(5)])
    tr_ts, tr_px, tr_q, tr_bm = tr
    px = bk.bp[i0] if side > 0 else bk.ap[i0]
    ahead = bk.bq[i0] if side > 0 else bk.aq[i0]
    for T in (30, 60, 300):
        mk = passive(px, ahead, q, side, tr_ts, tr_px, tr_q, tr_bm, t0, t0 + T * 1000)
        rest = q - sum(f for f, _ in mk)
        tk = [(rest, bk.mkt(t0 + T * 1000, rest, side))] if rest > 1e-12 else []
        out[f"LMT{T}"] = cost(mk, tk)
        out[f"fill{T}"] = 1 - rest / q
    for th in (0.3, 0.5):
        bad = out["imb"] * side > th
        out[f"IMB{th}"] = out["MKT"] if bad else out["LMT60"]
    return out


def main() -> None:
    rows = []
    for grp, syms in (("롱(대형)", LONG), ("숏(소형)", SHORT)):
        for s in syms:
            for f in sorted((SRC / "book" / s).glob("*.parquet")):
                ft = SRC / "trades" / s / f.name
                if not ft.exists():
                    continue
                b, t = pl.read_parquet(f), pl.read_parquet(ft)
                if b.height < 100:
                    continue
                bk = Book(b)
                tr = (t["ts"].to_numpy(), t["px"].to_numpy(), t["qty"].to_numpy(), t["bm"].to_numpy())
                day0 = int(pl.Series([f.stem]).str.to_datetime("%Y-%m-%d").dt.epoch("ms")[0])
                for h in range(0, 24, 3):
                    t0 = day0 + h * 3_600_000
                    i0, i1 = bk.ts.searchsorted(t0), bk.ts.searchsorted(t0 + WIN_MIN * 60_000)
                    if i1 - i0 < 10 or bk.ts[i0] - t0 > 5_000:      # 창 데이터가 없거나 시작이 5초 넘게 늦으면 제외
                        continue
                    for usd in SIZES:
                        for side in (1, -1):
                            r = run_event(bk, tr, t0, usd, side)
                            rows.append({"grp": grp, "sym": s, "day": f.stem, "h": h, "usd": usd, "side": side, **r})
    ev = pl.DataFrame(rows)
    ev.write_parquet("results/ob_exec_events.parquet")
    strat = ["MKT", "TWAP5", "LMT30", "LMT60", "LMT300", "IMB0.3", "IMB0.5"]
    md = ["# 호가 집행 백테스트 v1", "", __doc__ or "", "", f"사건 수 {ev.height:,} (종목·일·창·방향·크기)", "",
          "## 종목 그룹별 호가 상태 (사건 시점)", "", "| 그룹 | 스프레드 bp 중앙 | 최우선 잔량 $ 중앙 | 최우선 잔량 $ 10% |", "|---|---|---|---|"]
    for g in ev["grp"].unique(maintain_order=True):
        x = ev.filter(pl.col("grp") == g)
        md.append(f"| {g} | {x['spread_bp'].median():.2f} | {x['best_usd'].median():,.0f} | {x['best_usd'].quantile(0.1):,.0f} |")
    md += ["", "## 평균 비용 bp (수수료 포함, 도착 중간가 대비) — 괄호는 90% 분위", ""]
    md += ["| 그룹 | 크기 | " + " | ".join(strat) + " | 지정가 체결률 30/60/300초 |", "|---|---|" + "---|" * (len(strat) + 1)]
    for g in ev["grp"].unique(maintain_order=True):
        for usd in SIZES:
            x = ev.filter((pl.col("grp") == g) & (pl.col("usd") == usd))
            cells = [f"{x[c].mean():.2f} ({x[c].quantile(0.9):.1f})" for c in strat]
            fr = "/".join(f"{x[f'fill{T}'].mean():.0%}" for T in (30, 60, 300))
            md.append(f"| {g} | ${usd:,} | " + " | ".join(cells) + f" | {fr} |")
    md += ["", "## 시장가 대비 절감 (같은 사건 안 차이, 음수 = 시장가보다 쌈) — 평균 ± 표준오차 bp", "",
           "| 그룹 | 크기 | " + " | ".join(strat[1:]) + " |", "|---|---|" + "---|" * (len(strat) - 1)]
    for g in ev["grp"].unique(maintain_order=True):
        for usd in SIZES:
            x = ev.filter((pl.col("grp") == g) & (pl.col("usd") == usd))
            md.append(f"| {g} | ${usd:,} | " + " | ".join(
                f"{(x[c] - x['MKT']).mean():+.2f} ±{(x[c] - x['MKT']).std() / math.sqrt(x.height):.2f}" for c in strat[1:]) + " |")
    md += ["", "## 월별 (평균 bp, $10k)", "", "| 월 | 그룹 | " + " | ".join(strat) + " |", "|---|---|" + "---|" * len(strat)]
    for m in ("2023-09", "2024-03"):
        for g in ev["grp"].unique(maintain_order=True):
            x = ev.filter(pl.col("day").str.starts_with(m) & (pl.col("grp") == g) & (pl.col("usd") == 10_000))
            md.append(f"| {m} | {g} | " + " | ".join(f"{x[c].mean():.2f}" for c in strat) + " |")
    md += ["", "## 평균의 표준오차 (bp, $10k, 사건 독립 가정 — 같은 창의 매수·매도는 상관 있음)", ""]
    for g in ev["grp"].unique(maintain_order=True):
        x = ev.filter((pl.col("grp") == g) & (pl.col("usd") == 10_000))
        md.append(f"- {g}: " + ", ".join(f"{c} ±{x[c].std() / math.sqrt(x.height):.2f}" for c in strat))
    Path("results/ob_exec_v1.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
