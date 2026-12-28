"""B. 로그 베이시스 크로스섹션 (PERP3, IREF 2026 설계를 사전 고정해 재현·비용 반영).

신호(정각 h ∈ {0,8,16} UTC, h 이전 정보만): 직전 8시간 프리미엄 지수(무기한−지수, 바이낸스 premiumIndex 1h 종가) 평균.
포트폴리오: 전일 상위 50 유니버스에서 베이시스 하위 N 롱 / 상위 N 숏, 다리마다 동일가중(총 노출 2, 달러중립).
밴드: 보유 종목은 순위가 하위/상위 BAND 안이면 유지, 빈자리만 새로 채움(BAND=N 이면 매번 전부 교체).
손익: h 시가 → h+8 시가 무기한 수익률 − 펀딩(롱 지급·숏 수취, (h, h+8] 정산분).
비용(기준 편도 가정): 강화학습 2.85bp / 지정가 3.0bp / 시장가 7.1bp (기존 체결 연구의 하이퍼리퀴드 BTC·ETH·SOL 소액 기준). 하이퍼리퀴드 BTC·ETH·SOL 소액 기준이라 알트에는 낙관적 → 알트 현실 10bp(우리 ob_exec 실측 반영) 민감도 추가.

사전 판정 기준(결과 보기 전 고정, 2026-12-29):
  설계 기간 2023, 시험 기간 2024-01~2026-10. 설계는 PERP3 그대로(N=10, 8시간), 밴드만 {10,15,20} 세 개를 미리 정함.
  통과 = 시험 기간 강화학습 비용 후 평균 > 0 이고 t ≥ 2.4(밴드 3개 본페로니 보정), 설계 기간에도 비용 후 양수.
  비용 전 평균 ≤ 0 이면 체결과 무관하게 실패로 본다.
실행: python -m research.basis_xs → results/basis_xs_v1.md
"""
from __future__ import annotations

import math
from pathlib import Path

import duckdb
import polars as pl

RAW = "D:/crypto-data/raw"
N, HOLD = 10, 8
COSTS = {"강화학습 2.85bp": 2.85e-4, "지정가 3.0bp": 3.0e-4, "시장가 7.1bp": 7.1e-4, "알트 현실 10bp": 10e-4}
START = "2023-01-01"


def load() -> tuple[pl.DataFrame, pl.DataFrame]:
    uni = pl.read_parquet("D:/crypto-data/panel/daily.parquet", columns=["date", "symbol", "in_top50", "listed"]) \
        .filter(pl.col("in_top50") & pl.col("listed") & (pl.col("date") >= pl.date(2022, 12, 1)))
    # 전일 유니버스를 오늘 쓴다
    uni = uni.with_columns((pl.col("date") + pl.duration(days=1)).alias("date")).select("date", "symbol")
    syms = uni["symbol"].unique().to_list()
    q = lambda ds, col: f"""select symbol, ts, {col} from read_parquet('{RAW}/{ds}/*/*/*.parquet', hive_partitioning=1)
                           where symbol in ({",".join(repr(s) for s in syms)}) and ts >= 1669852800000"""
    prem = duckdb.sql(q("um_premium_1h", "close as prem")).pl()
    kl = duckdb.sql(q("um_klines_1h", "open")).pl()
    fu = duckdb.sql(q("um_funding", "funding_rate as fr")).pl()
    h = (kl.join(prem, on=["symbol", "ts"], how="left")
           .with_columns(pl.from_epoch("ts", time_unit="ms").alias("t")).sort("symbol", "t"))
    # 펀딩을 정산 시각이 속한 1시간 칸(정산 시각 = 칸 시작)으로
    fu = fu.with_columns(((pl.col("ts") // 3_600_000) * 3_600_000).alias("ts")).group_by("symbol", "ts").agg(pl.col("fr").sum())
    h = h.join(fu, on=["symbol", "ts"], how="left").with_columns(pl.col("fr").fill_null(0.0))
    h = h.with_columns(
        pl.col("prem").rolling_mean(HOLD, min_samples=6).shift(1).over("symbol").alias("sig"),     # h 이전 8칸
        (pl.col("open").shift(-HOLD).over("symbol") / pl.col("open") - 1).alias("r"),             # h 시가 → h+8 시가
        pl.col("fr").shift(-1).rolling_sum(HOLD, min_samples=1).over("symbol").alias("f"),        # (h, h+8] 정산
        ((pl.col("t").shift(-HOLD).over("symbol") - pl.col("t")) == pl.duration(hours=HOLD)).alias("cont"))
    reb = h.filter((pl.col("t").dt.hour() % HOLD == 0) & (pl.col("t") >= pl.datetime(2023, 1, 1)))
    reb = reb.with_columns(pl.col("t").dt.date().alias("date")).join(uni, on=["date", "symbol"], how="inner")
    return reb.filter(pl.col("sig").is_not_null()), uni


def simulate(reb: pl.DataFrame, band: int) -> pl.DataFrame:
    rows = []
    held_l: list[str] = []
    held_s: list[str] = []
    w_old: dict[str, float] = {}
    for t, g in reb.sort("t").group_by("t", maintain_order=True):
        g = g.sort("sig")
        syms = g["symbol"].to_list()
        if len(syms) < 4 * N:
            continue
        rank = {s: i for i, s in enumerate(syms)}
        n = len(syms)
        keep_l = [s for s in held_l if s in rank and rank[s] < band]
        keep_s = [s for s in held_s if s in rank and rank[s] >= n - band]
        held_l = keep_l + [s for s in syms if s not in keep_l][: N - len(keep_l)]
        held_s = keep_s + [s for s in reversed(syms) if s not in keep_s and s not in held_l][: N - len(keep_s)]
        w = {s: 1 / N for s in held_l} | {s: -1 / N for s in held_s}
        turn = sum(abs(w.get(s, 0) - w_old.get(s, 0)) for s in set(w) | set(w_old))
        gi = g.filter(pl.col("symbol").is_in(list(w))).with_columns(pl.col("r").fill_null(0.0))  # 공백·상폐 = 0
        wr = sum(w[s] * r for s, r in zip(gi["symbol"], gi["r"]))
        wf = -sum(w[s] * f for s, f in zip(gi["symbol"], gi["f"]))
        rows.append({"t": t[0], "price": wr, "fund": wf, "turn": turn})
        w_old = w   # ponytail: 보유 중 가격 드리프트로 인한 비중 변화는 무시(8시간 보유라 작음)
    return pl.DataFrame(rows)


def stats(p: pl.DataFrame, cost: float) -> dict:
    per_year = 365 * 24 / HOLD
    net = p["price"] + p["fund"] - p["turn"] * cost
    m, s = net.mean(), net.std()
    return {"총(가격)": p["price"].mean() * per_year, "펀딩": p["fund"].mean() * per_year,
            "비용": (p["turn"] * cost).mean() * per_year, "순": m * per_year,
            "샤프": m / s * math.sqrt(per_year) if s else float("nan"), "t": m / s * math.sqrt(len(net)) if s else float("nan"),
            "연회전": p["turn"].mean() * per_year,
            "거래당bp": (net.sum() / max(p["turn"].sum(), 1e-12)) * 1e4,   # 회전 1단위(편도)당 순손익
            "MDD": float(((1 + net).cum_prod() / (1 + net).cum_prod().cum_max() - 1).min())}


def main() -> None:
    reb, _ = load()
    out = ["# B. 로그 베이시스 크로스섹션 (PERP3 설계 고정, 비용 반영)", "",
           f"바이낸스 USDT 무기한 전일 상위 50, 2023-01~2026-10, 8시간 리밸런싱, 하위 {N} 롱/상위 {N} 숏 동일가중(총 노출 2).",
           "연율은 단순 연환산(총 노출 2 기준 자기자본 대비). 펀딩은 실제 정산분.", ""]
    for band in (N, 15, 20):
        p = simulate(reb, band)
        out += [f"## 밴드 {band} ({'매번 전부 교체' if band == N else f'순위 {band}위 안이면 유지'})", "",
                "| 기간 | 비용 | 가격 | 펀딩 | 비용 | 순 | 샤프 | t | MDD | 회전당 순(bp) | 연 회전(배) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
        for lab, a, b in [("설계 2023", "2023", "2024"), ("시험 2024~26", "2024", "2027"), ("2024", "2024", "2025"), ("2025", "2025", "2026"), ("2026", "2026", "2027")]:
            q = p.filter((pl.col("t").dt.year() >= int(a)) & (pl.col("t").dt.year() < int(b)))
            for cl, c in COSTS.items():
                s = stats(q, c)
                out.append(f"| {lab} | {cl} | {s['총(가격)']:+.1%} | {s['펀딩']:+.1%} | {-s['비용']:.1%} | **{s['순']:+.1%}** | {s['샤프']:.2f} | {s['t']:.1f} | {s['MDD']:.0%} | {s['거래당bp']:+.1f} | {s['연회전']:.0f} |")
        out.append("")
        p.write_parquet(f"results/basis_xs_band{band}.parquet")
    Path("results/basis_xs_v1.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
