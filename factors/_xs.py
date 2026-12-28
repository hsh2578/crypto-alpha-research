"""크로스섹션 공통 단계 — 전처리(prep) → 팩터 표준화(standardize) → 합성(composite).
명세: research/preprocessing.md §2~§5, docs/superpowers/specs/2026-11-18-m2-factors-design.md §5.2·§5.4.
팩터 함수는 이 모듈의 prep 출력(ret·logret 포함)을 받고, 표준화·합성은 여기서 한 번만 구현한다."""
from __future__ import annotations

import math
from datetime import date
from pathlib import Path

import polars as pl
import yaml

ROOT = Path(__file__).resolve().parent.parent
DEFAULT = {
    "universe_col": "in_top50", "horizons": [1, 5, 10], "min_obs_ratio": 0.8,
    "quantiles": 5, "top": 10, "bottom": 10, "min_leg": 5, "min_ic_n": 10, "cost": 0.0008, "ic_threshold": 0.02,
}
RET_MAX = 10.0        # 일수익률 > 1,000% → 결측 (실측 2건: MDT 2026-10-21 +147,270%, NU 2026-11-12 +2,234%, 거래대금 수십만$ 글리치)
# Open Crypto 의 "≥300% 뒤 이틀 누적 <50% → 결측" 규칙은 쓰지 않는다: 우리 데이터에서 걸리는 12건(DOGE 2021-01-28, AIA·JCT·AKE 스퀴즈 등)이
# 전부 거래대금 수억~수십억$ 의 실제 사건이라 적용하면 숏다리 스퀴즈 손실이 사라진다(11/18 리뷰 뒤 실측, research/preprocessing.md §3).


def load_cfg(path: str | Path = ROOT / "config" / "m2.yaml") -> dict:
    cfg = {**DEFAULT, **yaml.safe_load(Path(path).read_text(encoding="utf-8"))}
    ca = ROOT / "config" / "corporate_actions.yaml"
    cfg["corporate_actions"] = yaml.safe_load(ca.read_text(encoding="utf-8")) or [] if ca.exists() else []
    return cfg


def min_obs(window: int, ratio: float = 0.8) -> int:
    return math.ceil(window * ratio)


def prep(panel: pl.DataFrame, cfg: dict) -> pl.DataFrame:
    """listed·거래량>0 행만 남기고 ret/logret/fwd_h/uni 를 붙인다. 공백은 행 없음(결측 유지), shift 는 유효 행 기준."""
    df = (panel.filter(pl.col("listed") & (pl.col("quote_volume") > 0))
          .sort("symbol", "date")
          .with_columns((pl.col("close") / pl.col("close").shift(1).over("symbol") - 1).alias("ret")))
    # 이상치: >1000% → null (액면 조정 날과 함께 ret·전방수익률 모두 결측)
    bad = pl.col("ret") > RET_MAX
    for a in cfg.get("corporate_actions", []):
        d = a["date"] if isinstance(a["date"], date) else date.fromisoformat(str(a["date"]))
        bad = bad | ((pl.col("symbol") == a["symbol"]) & (pl.col("date") == d))
    df = df.with_columns(pl.when(bad).then(None).otherwise(pl.col("ret")).alias("ret"), bad.alias("_bad"))
    df = df.with_columns((1 + pl.col("ret")).log().alias("logret"))
    # 전방수익률: t 종가 신호 → t+1 시가 체결 → t+h 종가. 달력 기준(사이 공백·이상치·액면조정 날이 있으면 null)
    sym = pl.col("symbol")
    days_to = lambda k: (pl.col("date").shift(-k).over(sym) - pl.col("date")).dt.total_days()
    nxt_open = pl.col("open").shift(-1).over(sym)
    fwds = []
    for h in cfg["horizons"]:
        clean = ~pl.any_horizontal([pl.col("_bad").shift(-k).over(sym).fill_null(True) for k in range(1, h + 1)])
        ok = (days_to(1) == 1) & (days_to(h) == h) & clean
        fwds.append(pl.when(ok).then(pl.col("close").shift(-h).over(sym) / nxt_open - 1).alias(f"fwd_{h}"))
    df = df.with_columns(fwds).drop("_bad")
    return df.with_columns(pl.col(cfg["universe_col"]).fill_null(False).alias("uni"))


def standardize(f: pl.DataFrame, uni: pl.DataFrame, sign: int) -> pl.DataFrame:
    """[date,symbol,value] → 그날 유니버스 안 비null 만: 1/99% 윈저화 → rank/(n+1)−0.5 → ×sign. 밖·null 은 행 없음."""
    df = (f.join(uni.filter(pl.col("uni")).select("date", "symbol"), on=["date", "symbol"], how="inner")
          .filter(pl.col("value").is_not_null() & pl.col("value").is_finite()))
    lo, hi = pl.col("value").quantile(0.01).over("date"), pl.col("value").quantile(0.99).over("date")
    return (df.with_columns(pl.col("value").clip(lo, hi).alias("value"))
              .with_columns(((pl.col("value").rank("average").over("date") / (pl.len().over("date") + 1) - 0.5) * sign)
                            .alias("score"))
              .select("date", "symbol", "score"))


def composite(scores: dict[str, pl.DataFrame]) -> pl.DataFrame:
    """팩터 점수 평균. 유효 팩터 수 < ceil(k/2) 면 null."""
    names = list(scores)
    df = None
    for n in names:
        s = scores[n].select("date", "symbol", pl.col("score").alias(n))
        df = s if df is None else df.join(s, on=["date", "symbol"], how="full", coalesce=True)
    need = math.ceil(len(names) / 2)
    n_valid = pl.sum_horizontal([pl.col(n).is_not_null() for n in names]).alias("n_valid")
    return (df.with_columns(n_valid)
              .with_columns(pl.when(pl.col("n_valid") >= need).then(pl.mean_horizontal(names)).otherwise(None).alias("score"))
              .select("date", "symbol", "score", "n_valid"))
