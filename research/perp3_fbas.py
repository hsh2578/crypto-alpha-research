"""PERP3 FBAS 팩터를 원문 그대로 재현하고, 실측 체결 비용(시장가·지정가·규칙·강화학습)을 붙인다 (2026-12-29).

원문: Cao·Luo·Cheng·Dong (2026) IREF 112, 105967, 식 (34)~(36), 표 4.
- 기간: INS 2019-10-01~2023-07-01, OOS 2023-07-02~2026-07-01 (UTC). 0·8·16시 형성, 다음 8시간 보유.
- 적격: 가격 이력 7일 이상, 직전 7일 평균 일 선물 거래대금 > $100만, 짝 현물 존재, 다음 구간 손익 완전. 스테이블 제외.
- BAS = log(선물가 / 현물가). 현물가는 바이낸스 지수가격(현물 거래소 가중) 1h 종가로 대신한다(현물 1h 는 298종목뿐).
  짝 현물 존재 여부는 바이낸스 현물 USDT 일봉(1000·1000000 접두 제거 매칭)으로 판정.
- SPV = ½·Direction + ½·LowTurnover. Direction = clip(2B/V−1) 의 창 평균 순위(B 테이커 매수 대금, V 대금),
  LowTurnover = log(창 평균 일 대금) 순위 뒤집기. 창 1·7·14·21·28·56·112·350일 순위 평균, 4개 이상 필요.
- 2×3: SPV 중앙값으로 나누고 각 그룹 안에서 BAS 30·70 백분위. FBAS = ¼(L,ℓ + L,h) − ¼(H,ℓ + H,h), 총 명목 1.
- 손익: 선물 가격수익 − 펀딩(롱 지급, (t, t+8] 정산분). 주 단위 합산, Newey–West 4래그.
비용(사전 고정): 하이퍼리퀴드 L3 2026-07 선물만 실측(알트 5종 평균, 지연 500ms) 왕복/2 를 주문 금액별 보간.
  주문 금액 = 자본 × |비중 변화|. 자본 $1만·$10만·$100만.
사전 판정(결과 보기 전 고정):
  재현 성공 = OOS 비용 전 주 평균이 원문 0.701% 의 절반~1.5배(0.35~1.05%) 이고 t ≥ 3.
  전략 통과 = OOS 비용 후 주 평균 > 0, NW t ≥ 2 (자본 $10만 기준). 방법 간 차이는 같은 주문에서의 비용 차이.
실행: python -m research.perp3_fbas → results/perp3_fbas_v1.md
"""
from __future__ import annotations

import math
from datetime import datetime
from pathlib import Path

import duckdb
import numpy as np
import polars as pl

RAW = "D:/crypto-data/raw"
WINS = (1, 7, 14, 21, 28, 56, 112, 350)
STABLE = {"USDCUSDT", "FDUSDUSDT", "TUSDUSDT", "BUSDUSDT", "USDPUSDT", "DAIUSDT", "USDEUSDT", "EURUSDT", "AEURUSDT"}
INS = (datetime(2019, 10, 1), datetime(2023, 7, 1, 23))
OOS = (datetime(2023, 7, 2), datetime(2026, 7, 1, 23))
NAME = {"A": "시장가", "B": "지정가(240초 뒤 시장가)", "C": "단순 규칙", "R": "강화학습"}
CAPS = (1e4, 1e5, 1e6)
SLICES = (None, 250, 500)   # 주문 쪼개기: 조각 금액 상한(네 방법 공통), None = 쪼개지 않음
CURVE = "results/rl_exec_size_perp_trained.csv"


def q(ds: str, cols: str, since: int = 1567296000000) -> pl.DataFrame:   # 2019-09-01
    return duckdb.sql(f"select symbol, ts, {cols} from read_parquet('{RAW}/{ds}/*/*/*.parquet', hive_partitioning=1) "
                      f"where ts >= {since}").pl()


def spot_set() -> pl.DataFrame:
    s = q("spot_klines_1d", "close", 1500000000000).filter(pl.col("symbol").str.ends_with("USDT"))
    return s.select(pl.col("symbol").alias("spot"), pl.from_epoch("ts", time_unit="ms").dt.date().alias("date")).unique()


def panel() -> pl.DataFrame:
    kl = q("um_klines_1h", "close, quote_volume as v, taker_buy_quote_volume as b")
    ix = q("um_indexprice_1h", "close as ix")
    fu = q("um_funding", "funding_rate as fr").with_columns(((pl.col("ts") // 3_600_000) * 3_600_000).alias("ts")) \
        .group_by("symbol", "ts").agg(pl.col("fr").sum())
    h = kl.join(ix, on=["symbol", "ts"], how="left").join(fu, on=["symbol", "ts"], how="left") \
        .with_columns(pl.col("fr").fill_null(0.0)).sort("symbol", "ts")
    H = 3_600_000
    feats = [
        (pl.col("ts") - pl.col("ts").min().over("symbol") >= 7 * 24 * H).alias("hist7"),
        (pl.col("v").rolling_sum(168, min_samples=134).over("symbol") / 7).alias("adv7"),
        (pl.col("close").shift(-8).over("symbol") / pl.col("close") - 1).alias("pr"),
        (pl.col("ix").shift(-8).over("symbol") / pl.col("ix") - 1).alias("sr"),
        pl.col("fr").shift(-9).rolling_sum(8, min_samples=8).over("symbol").alias("f"),
        ((pl.col("ts").shift(-8).over("symbol") - pl.col("ts")) == 8 * H).alias("cont"),
        (pl.col("close") / pl.col("ix")).log().alias("bas"),
    ]
    b24 = pl.col("b").rolling_sum(24, min_samples=20).over("symbol")
    v24 = pl.col("v").rolling_sum(24, min_samples=20).over("symbol")
    h = h.with_columns(feats + [(2 * b24 / v24 - 1).clip(-1, 1).alias("d24")])
    h = h.with_columns(
        [pl.col("d24").rolling_mean(24 * w, min_samples=int(24 * w * 0.8)).over("symbol").alias(f"dir{w}") for w in WINS]
        + [(pl.col("v").rolling_sum(24 * w, min_samples=int(24 * w * 0.8)).over("symbol") / w).log().alias(f"to{w}") for w in WINS])
    # 정보 행 = 형성 시각 t 직전 1시간 봉(ts = t − 1h). 형성 시각 0·8·16시.
    h = h.with_columns(pl.from_epoch(pl.col("ts") + H, time_unit="ms").alias("t"))
    h = h.filter((pl.col("t").dt.hour() % 8 == 0) & (pl.col("t") >= INS[0]) & (pl.col("t") <= OOS[1]))
    sp = spot_set()
    base = pl.col("symbol").str.replace(r"^1000000|^1000", "")
    sp = sp.with_columns(pl.lit(True).alias("ok"))
    h = h.with_columns(pl.col("t").dt.date().alias("date"), base.alias("spot"))
    h = h.join(sp, on=["spot", "date"], how="left") \
        .join(sp.rename({"spot": "symbol", "ok": "ok0"}), on=["symbol", "date"], how="left") \
        .with_columns((pl.col("ok").fill_null(False) | pl.col("ok0").fill_null(False)).alias("matched"))
    elig = (pl.col("hist7") & (pl.col("adv7") > 1e6) & pl.col("matched") & ~pl.col("symbol").is_in(list(STABLE))
            & pl.col("bas").is_finite() & pl.col("pr").is_not_null() & pl.col("sr").is_not_null() & pl.col("cont"))
    e = h.filter(elig)
    # SPV: 창마다 적격 집합 안 백분위 순위, 성분별로 4개 이상 창 평균
    rk = lambda c: (pl.col(c).rank("average").over("t") / pl.col(c).count().over("t"))
    e = e.with_columns([rk(f"dir{w}").alias(f"rd{w}") for w in WINS] + [(1 - rk(f"to{w}")).alias(f"rt{w}") for w in WINS])
    rd = [f"rd{w}" for w in WINS]
    rt = [f"rt{w}" for w in WINS]
    e = e.with_columns(
        pl.when(pl.sum_horizontal([pl.col(c).is_not_null() for c in rd]) >= 4).then(pl.mean_horizontal(rd)).alias("D"),
        pl.when(pl.sum_horizontal([pl.col(c).is_not_null() for c in rt]) >= 4).then(pl.mean_horizontal(rt)).alias("LT"))
    e = e.with_columns((0.5 * pl.col("D") + 0.5 * pl.col("LT")).alias("spv")).filter(pl.col("spv").is_not_null())
    e = e.with_columns((pl.col("spv") > pl.col("spv").median().over("t")).alias("hi_spv"))
    g = ["t", "hi_spv"]
    e = e.with_columns(pl.col("bas").quantile(0.3).over(g).alias("q30"), pl.col("bas").quantile(0.7).over(g).alias("q70"))
    e = e.with_columns(pl.when(pl.col("bas") <= pl.col("q30")).then(pl.lit("L"))
                       .when(pl.col("bas") >= pl.col("q70")).then(pl.lit("H")).otherwise(pl.lit("M")).alias("cell"))
    e = e.with_columns(pl.len().over("t", "hi_spv", "cell").alias("n_cell"))
    e = e.with_columns(pl.when(pl.col("cell") == "L").then(0.25 / pl.col("n_cell"))
                       .when(pl.col("cell") == "H").then(-0.25 / pl.col("n_cell")).otherwise(0.0).alias("w"))
    return e.select("t", "symbol", "w", "pr", "sr", "f", "bas", pl.len().over("t").alias("n_elig"))


def curve() -> dict[str, tuple[np.ndarray, np.ndarray]]:
    d = pl.read_csv(CURVE).filter(pl.col("latency") == 500).group_by("policy", "usd").agg(pl.col("roundtrip_bp").mean()).sort("usd")
    return {p: (d.filter(pl.col("policy") == p)["usd"].to_numpy(), d.filter(pl.col("policy") == p)["roundtrip_bp"].to_numpy()) for p in NAME}


def simulate(e: pl.DataFrame, cv) -> pl.DataFrame:
    rows, w_old = [], {}
    for (t,), g in e.filter(pl.col("w") != 0).sort("t").group_by("t", maintain_order=True):
        w = dict(zip(g["symbol"], g["w"]))
        tot = float((g["w"] * (g["pr"] - g["f"])).sum())
        spot = float((g["w"] * g["sr"]).sum())
        dw = np.array([abs(w.get(s, 0.0) - w_old.get(s, 0.0)) for s in set(w) | set(w_old)])
        r = {"t": t, "tot": tot, "spot": spot, "bf": tot - spot, "turn": float(dw.sum()), "n": int(g["n_elig"][0])}
        for cap in CAPS:
            for sl in SLICES:
                q = dw * cap if sl is None else np.minimum(dw * cap, sl)   # 조각 하나의 금액
                for p, (x, y) in cv.items():   # 편도 = 왕복/2
                    r[f"c_{p}_{int(cap)}{'' if sl is None else f'_s{sl}'}"] = float((dw * np.interp(q, x, y) / 2 * 1e-4).sum())
        rows.append(r)
        w_old = w   # ponytail: 8시간 보유 중 가격 드리프트로 인한 비중 변화 무시
    return pl.DataFrame(rows)


def weekly(p: pl.DataFrame, cols: list[str]) -> pl.DataFrame:
    return p.with_columns(pl.col("t").dt.truncate("1w").alias("wk")).group_by("wk").agg([pl.col(c).sum() for c in cols]).sort("wk")


def nw(x: np.ndarray, lags: int = 4) -> tuple[float, float]:
    x = x[~np.isnan(x)]
    n, m = len(x), x.mean()
    u = x - m
    v = (u @ u) / n + 2 * sum((1 - k / (lags + 1)) * (u[k:] @ u[:-k]) / n for k in range(1, lags + 1))
    return m, m / math.sqrt(v / n)


def main() -> None:
    cv = curve()
    cache = Path("results/perp3_fbas_panel.parquet")
    e = pl.read_parquet(cache) if cache.exists() else panel()
    e.write_parquet(cache)
    p = simulate(e, cv)
    p.write_parquet("results/perp3_fbas_8h.parquet")
    cc = [c for c in p.columns if c.startswith("c_")]
    out = ["# PERP3 FBAS 원문 재현 + 실측 체결 비용", "",
           "원문 설계 그대로(적격 전 종목, SPV 2×3 조건부 정렬, 8시간, 총 명목 1). 현물가는 바이낸스 지수가격으로 대신. 주 단위 합산, NW 4래그.", ""]
    out += ["## 1. 재현: 비용 전 (주 %, 괄호 t)", "", "| 기간 | 적격 평균 | 총수익 | 현물 다리 | 베이시스–펀딩 다리 | 원문 총수익 | 원문 현물 | 원문 베이시스–펀딩 |", "|---|---|---|---|---|---|---|---|"]
    paper = {"INS": ("1.956 (8.89)", "0.159 (0.83)", "1.797 (23.45)"), "OOS": ("0.701 (7.47)", "−1.138 (−9.18)", "1.840 (15.32)")}
    res = {}
    for lab, (a, b) in {"INS": INS, "OOS": OOS}.items():
        s = p.filter(pl.col("t").is_between(a, b))
        wk = weekly(s, ["tot", "spot", "bf", "turn"] + cc)
        res[lab] = (s, wk)
        cell = [f"{nw(wk[c].to_numpy())[0]*100:+.3f} ({nw(wk[c].to_numpy())[1]:.2f})" for c in ("tot", "spot", "bf")]
        out.append(f"| {lab} | {s['n'].mean():.1f} | " + " | ".join(cell) + " | " + " | ".join(paper[lab]) + " |")
    s, wk = res["OOS"]
    m_tot = wk["tot"].mean()
    turn_w = wk["turn"].mean()
    out += ["", "## 2. 회전율과 손익분기", "",
            f"OOS 8시간당 회전(편도 합 |Δw|) 평균 {s['turn'].mean():.3f}, 주당 {turn_w:.2f}.",
            f"손익분기 편도 비용 = 주 총수익 / 주 회전 = **{m_tot / turn_w * 1e4:.2f}bp**.", "",
            "## 3. OOS 비용 후 (주 %, 괄호 NW t) — 체결 방법별, 자본별", "",
            "| 자본 | " + " | ".join(NAME.values()) + " | 강화학습−지정가 (주 %p) |", "|---|---|---|---|---|---|"]
    for cap in CAPS:
        cells, net = [], {}
        for pk in NAME:
            x = (wk["tot"] - wk[f"c_{pk}_{int(cap)}"]).to_numpy()
            net[pk] = x
            m, t = nw(x)
            cells.append(f"{m*100:+.3f} ({t:.2f})")
        dm, dt = nw(net["R"] - net["B"])
        out.append(f"| ${cap:,.0f} | " + " | ".join(cells) + f" | {dm*100:+.4f} (t {dt:.1f}) |")
    out += ["", "## 3b. 주문 쪼개기(네 방법 공통) — OOS 비용 후 (주 %, 괄호 NW t)", "",
            "| 자본 | 조각 | " + " | ".join(NAME.values()) + " | 강화학습−지정가 (주 %p) | 연 환산 %p |", "|---|---|---|---|---|---|---|---|"]
    for cap in CAPS:
        for sl in SLICES[1:]:
            net = {pk: (wk["tot"] - wk[f"c_{pk}_{int(cap)}_s{sl}"]).to_numpy() for pk in NAME}
            dm, dt = nw(net["R"] - net["B"])
            out.append(f"| ${cap:,.0f} | ${sl} | " + " | ".join(f"{nw(net[pk])[0]*100:+.3f} ({nw(net[pk])[1]:.2f})" for pk in NAME)
                       + f" | {dm*100:+.4f} (t {dt:.1f}) | {dm*52*100:+.2f} |")
    out += ["", "## 4. OOS 주 비용 (%) — 방법별", "", "| 자본 | " + " | ".join(NAME.values()) + " |", "|---|---|---|---|---|"]
    for cap in CAPS:
        out.append(f"| ${cap:,.0f} | " + " | ".join(f"{wk[f'c_{pk}_{int(cap)}'].mean()*100:.3f}" for pk in NAME) + " |")
    dwmed = None
    out += ["", "## 5. 연도별 OOS 비용 전/후 (주 %, 자본 $10만)", "", "| 연도 | 비용 전 | " + " | ".join(NAME.values()) + " |", "|---|---|---|---|---|---|"]
    for y in (2023, 2024, 2025, 2026):
        wy = wk.filter(pl.col("wk").dt.year() == y)
        if wy.height < 5:
            continue
        out.append(f"| {y} | {nw(wy['tot'].to_numpy())[0]*100:+.3f} | " + " | ".join(
            f"{nw((wy['tot'] - wy[f'c_{pk}_100000']).to_numpy())[0]*100:+.3f}" for pk in NAME) + " |")
    Path("results/perp3_fbas_v1.md").write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
