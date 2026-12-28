"""C. 15분 경계 주문흐름 → 4~12시간 보유 (Kim·Hansen 2026, arXiv 2607.09426 재현 + 비용 + 진입 지연).

사전 고정(2026-12-29, 결과 보기 전):
  코인: 논문의 바이낸스 USDT 무기한 6종(BTC ETH XRP SOL DOGE ADA), 1분봉 테이커 매수 거래대금.
  신호 2개: (a) 경계 1분 불균형 = (2·테이커매수 − 거래대금)/거래대금, 경계 분(:00 :15 :30 :45) 한 개
            (b) 직전 15분 창 불균형. 각각 과거 30일 경계 값의 표준편차로 나눈 z, s = clip(z, −2, 2)/2.
  거래: 경계마다 s 만큼(자본의 1/32) 진입, 8시간 보유(32개 트랜치가 겹침). 진입 = 경계 + 1분 + 지연 d분의 시가.
  기간: 설계 2021~2023(논문 표본과 겹침), 시험 2024-01~2026-10.
  비용(편도, 팀 가정): 강화학습 2.85 / 지정가 3.0 / 시장가 7.1bp. 트랜치마다 진입·청산 왕복을 따로 매김(보수적 상한)
        과 겹치는 트랜치를 상쇄한 순포지션 회전(하한) 둘 다 보고.
  통과 = 시험 기간, 지정가 비용(순포지션 회전 기준) 후 평균 > 0, t ≥ 2.4(신호 2개 × 지평 보정), 설계 기간도 양수.
  비용 전 ≤ 0 이면 실패.
실행: python -m research.ofi_15m → results/ofi_15m_v1.md
"""
from __future__ import annotations

import math
from pathlib import Path

import duckdb
import polars as pl

RAW = "D:/crypto-data/raw/um_klines_1m"
COINS = ["BTCUSDT", "ETHUSDT", "XRPUSDT", "SOLUSDT", "DOGEUSDT", "ADAUSDT"]
HOLD_MIN, NTR = 480, 32
DELAYS = [0, 1, 4, 10]
COSTS = {"강화학습 2.85bp": 2.85e-4, "지정가 3.0bp": 3.0e-4, "시장가 7.1bp": 7.1e-4}


def coin_frame(sym: str) -> pl.DataFrame:
    m = duckdb.sql(f"""select ts, open, quote_volume qv, taker_buy_quote_volume tbq
                       from read_parquet('{RAW}/symbol={sym}/*/*.parquet') where ts >= 1609459200000 order by ts""").pl()
    m = m.unique("ts").sort("ts")
    # 1분 격자에 맞춰 빈 분을 채운다(시가는 직전 값으로, 거래대금 0)
    grid = pl.DataFrame({"ts": pl.int_range(m["ts"].min(), m["ts"].max() + 60_000, 60_000, eager=True)})
    m = grid.join(m, on="ts", how="left").with_columns(pl.col("open").forward_fill(), pl.col("qv").fill_null(0.0), pl.col("tbq").fill_null(0.0))
    imb1 = pl.when(pl.col("qv") > 0).then((2 * pl.col("tbq") - pl.col("qv")) / pl.col("qv")).otherwise(None)
    q15, t15 = pl.col("qv").rolling_sum(15), pl.col("tbq").rolling_sum(15)
    m = m.with_columns(imb1.alias("a"),
                       pl.when(q15 > 0).then((2 * t15 - q15) / q15).otherwise(None).shift(1).alias("b"))  # 경계 직전 15분
    for d in DELAYS:   # 경계 분 다음 분 + d 의 시가 → 그로부터 480분 뒤 시가 (청산 시각은 지연과 함께 밀림 없이 고정: 경계+1+480)
        m = m.with_columns((pl.col("open").shift(-(HOLD_MIN + 1)) / pl.col("open").shift(-(1 + d)) - 1).alias(f"r{d}"))
    m = m.with_columns(pl.from_epoch("ts", time_unit="ms").alias("t")).filter(pl.col("t").dt.minute() % 15 == 0)
    for s in ("a", "b"):   # 과거 30일(2,880 경계) 표준편차, 현재 값 제외
        m = m.with_columns((pl.col(s) / pl.col(s).shift(1).rolling_std(2880, min_samples=1000)).clip(-2, 2).truediv(2).alias(f"s_{s}"))
    return m.with_columns(pl.lit(sym).alias("sym")).drop("open", "qv", "tbq", "ts")


def summarize(df: pl.DataFrame, sig: str, d: int, cost: float) -> dict:
    x = df.filter(pl.col(sig).is_not_null() & pl.col(f"r{d}").is_not_null())
    tr = x[sig] * x[f"r{d}"] / NTR                              # 트랜치 손익(자본 대비)
    gross = tr
    # 순포지션: 코인별로 직전 32개 트랜치 합 → 15분마다 변화량이 회전
    pos = x.sort("sym", "t").with_columns((pl.col(sig) / NTR).rolling_sum(NTR, min_samples=1).over("sym").alias("pos"))
    net_turn = pos.with_columns(pl.col("pos").diff().abs().over("sym").fill_null(0.0).alias("dt"))["dt"]
    bpy = 365 * 96 / len(COINS)                                  # 코인당 연 경계 수로 나눠 코인 동일 자본 연율
    daily = x.with_columns((pl.col(sig) * pl.col(f"r{d}") / NTR).alias("p")).group_by(pl.col("t").dt.date()).agg(pl.col("p").sum() / len(COINS))
    n_days = daily.height
    g = gross.sum() / len(COINS) / (n_days / 365)
    c_up = (x[sig].abs() / NTR * 2 * cost).sum() / len(COINS) / (n_days / 365)
    c_lo = (net_turn * cost).sum() / len(COINS) / (n_days / 365)
    dp = daily["p"]
    t = dp.mean() / dp.std() * math.sqrt(n_days) if dp.std() else float("nan")
    lo_daily = dp - c_lo / 365
    t_net = lo_daily.mean() / lo_daily.std() * math.sqrt(n_days)
    return {"총": g, "비용상한": c_up, "비용하한": c_lo, "순(하한비용)": g - c_lo, "순(상한비용)": g - c_up,
            "t총": t, "t순": t_net, "거래당bp": float((x[sig].sign() * x[f"r{d}"]).mean() * 1e4)}


def main() -> None:
    df = pl.concat([coin_frame(s) for s in COINS])
    out = ["# C. 15분 경계 주문흐름 → 8시간 보유 (Kim·Hansen 2026 재현, 비용·지연 반영)", "",
           "바이낸스 USDT 무기한 6종 1분봉, 코인 동일 자본, 경계마다 자본 1/32 진입·8시간 보유. 연율은 자기자본 대비.", "",
           "거래당bp = 신호 방향으로 들고 있을 때 8시간 평균 수익(크기 무시, 비용 전).", ""]
    periods = [("설계 2021~23", 2021, 2023), ("시험 2024~26", 2024, 2026), ("2024", 2024, 2024), ("2025", 2025, 2025), ("2026", 2026, 2026)]
    for sig, lab in (("s_a", "(a) 경계 1분"), ("s_b", "(b) 직전 15분 창")):
        out += [f"## 신호 {lab}", "", "### 비용 전 / 진입 지연별 (거래당 bp, 연율)", "",
                "| 기간 | 지연 0분 | 1분 | 4분 | 10분 | 연 총수익(0분) | t |", "|---|---|---|---|---|---|---|"]
        for pl_, a, b in periods:
            q = df.filter(pl.col("t").dt.year().is_between(a, b))
            r = {d: summarize(q, sig, d, 0.0) for d in DELAYS}
            out.append(f"| {pl_} | " + " | ".join(f"{r[d]['거래당bp']:+.2f}" for d in DELAYS) + f" | {r[0]['총']:+.2%} | {r[0]['t총']:.1f} |")
        out += ["", "### 비용 후 (지연 1분)", "", "| 기간 | 비용 | 총 | 비용(순포지션) | 순 | t | 비용(트랜치별, 상한) | 순 |", "|---|---|---|---|---|---|---|---|"]
        for pl_, a, b in periods[:2]:
            q = df.filter(pl.col("t").dt.year().is_between(a, b))
            for cl, c in COSTS.items():
                s = summarize(q, sig, 1, c)
                out.append(f"| {pl_} | {cl} | {s['총']:+.2%} | {-s['비용하한']:.2%} | **{s['순(하한비용)']:+.2%}** | {s['t순']:.1f} | {-s['비용상한']:.2%} | {s['순(상한비용)']:+.2%} |")
        out.append("")
    Path("results/ofi_15m_v1.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
