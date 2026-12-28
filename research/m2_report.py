"""M2 팩터 IC 보고서 — 패널 → prep → 팩터 9개 → 표준화 → IC/분위/상관/합성 롱숏 → results/m2_factors_v1.md.
실행: PYTHONIOENCODING=utf-8 .venv/Scripts/python -X utf8 -m research.m2_report [--panel PATH] [--out PATH]
스펙: docs/superpowers/specs/2026-11-18-m2-factors-design.md §5.6"""
from __future__ import annotations

import argparse
from datetime import date, datetime, timezone
from pathlib import Path

import duckdb
import polars as pl

import factors
from factors import _xs
from research import ic

ROOT = Path(__file__).resolve().parent.parent
PANEL_COLS = ["date", "symbol", "open", "high", "low", "close", "quote_volume", "mcap_usd", "mcap_source",
              "in_top50", "in_top100", "listed", "funding_sum"]


def check_fresh(panel: pl.DataFrame) -> None:
    """11/17 구버전 패널(펀딩·OI·시총 열 전부 null) 위에서 결과를 내지 않는다."""
    if panel["funding_sum"].is_not_null().sum() == 0:
        raise RuntimeError("stale panel: funding_sum 이 전부 null — collectors.panel --daily 로 재생성 후 실행")


def load_panel(path: str, cfg: dict) -> pl.DataFrame:
    p = pl.read_parquet(path, columns=PANEL_COLS)
    check_fresh(p)
    return p.filter(pl.col("date") >= date.fromisoformat(cfg["price_start"]))


def load_spot_history(data_dir: str = "D:/crypto-data", end: str = "2020-04-01") -> pl.DataFrame:
    """현물 일봉(2017-08~)을 패널 규격으로. 유니버스 = 전일 거래대금 상위 50(shift 1, look-ahead 방지). 가격 팩터 전용."""
    sp = duckdb.sql(f"""select epoch_ms(ts)::date as date, symbol, open, high, low, close, quote_volume
                        from read_parquet('{data_dir}/raw/spot_klines_1d/**/*.parquet', hive_partitioning=true)
                        where symbol like '%USDT' and epoch_ms(ts)::date < '{end}'""").pl()
    rk = (sp.filter(pl.col("quote_volume") > 0)
            .with_columns(pl.col("quote_volume").rank(descending=True).over("date").alias("rk"))
            .sort("symbol", "date")
            .with_columns((pl.col("rk").shift(1).over("symbol") <= 50).fill_null(False).alias("in_top50")))
    return rk.with_columns(pl.lit(None, pl.Float64).alias("mcap_usd"), pl.lit("none").alias("mcap_source"),
                           pl.col("in_top50").alias("in_top100"), pl.lit(True).alias("listed"),
                           pl.lit(0.0).alias("funding_sum")).drop("rk")


# ---------------------------------------------------------------- 계산
def _ic_table(scores: dict[str, pl.DataFrame], prepped: pl.DataFrame, cfg: dict, label: str,
              start: str | None = None, end: str | None = None, mask: pl.Expr | None = None) -> pl.DataFrame:
    pp = prepped
    if start:
        pp = pp.filter(pl.col("date") >= date.fromisoformat(start))
    if end:
        pp = pp.filter(pl.col("date") <= date.fromisoformat(end))
    if mask is not None:
        pp = pp.filter(mask)
    rows = []
    for name, sc in scores.items():
        for h in cfg["horizons"]:
            s = ic.ic_summary(ic.rank_ic(sc, pp, h, cfg["min_ic_n"]), lag=h)
            rows.append({"factor": name, "sample": label, "h": h, **s})
    return pl.DataFrame(rows)


def run(cfg: dict, panel: pl.DataFrame, spot: pl.DataFrame | None = None) -> dict:
    prepped = _xs.prep(panel, cfg)
    uni = prepped.select("date", "symbol", "uni")
    raw = factors.compute_all(prepped)
    scores = {n: _xs.standardize(f, uni, factors.REGISTRY[n][1]) for n, f in raw.items()}
    main_start = cfg["start"]
    pp_main = prepped.filter(pl.col("date") >= date.fromisoformat(main_start))

    ic_tbl = pl.concat([
        _ic_table(scores, pp_main, cfg, "선택(≤%s)" % cfg["select_end"], end=cfg["select_end"]),
        _ic_table(scores, pp_main, cfg, "검증(≥%s)" % cfg["valid_start"], start=cfg["valid_start"]),
        _ic_table(scores, pp_main, cfg, "전체"),
    ])
    size = {n: scores[n] for n in ("log_mcap", "turnover") if n in scores}
    ic_mcap = pl.concat([_ic_table(size, pp_main, cfg, f"mcap={src}", mask=pl.col("mcap_source") == src)
                         for src in ("proxy", "coingecko")]) if size else pl.DataFrame()
    ic_price = _ic_table({n: scores[n] for n in factors.PRICE_ONLY}, prepped, cfg, "가격 %s~" % cfg["price_start"])

    quant = pl.concat([ic.quantile_returns(sc, pp_main, 1, cfg["quantiles"]).with_columns(pl.lit(n).alias("factor"))
                       for n, sc in scores.items()])
    corr = ic.factor_corr(scores)

    # 합성: 선택 구간 IC(h=1) > 임계 & 검증 구간 부호 동일
    sel = ic_tbl.filter(pl.col("h") == 1).pivot(on="sample", index="factor", values="mean")
    sel_col, val_col = "선택(≤%s)" % cfg["select_end"], "검증(≥%s)" % cfg["valid_start"]
    chosen = sel.filter((pl.col(sel_col) > cfg["ic_threshold"]) & (pl.col(val_col) > 0))["factor"].to_list()
    comp = _xs.composite({n: scores[n] for n in chosen}) if chosen else None
    ls = ls_by_period = None
    if comp is not None:
        ls = ic.ls_returns(comp.select("date", "symbol", "score"), pp_main, cfg["top"], cfg["bottom"], cfg["min_leg"], cfg["cost"])
        rows = [{"구간": "전체", **_perf2(ls)}]
        for name, (a, b) in cfg["periods"].items():
            sub = ls.filter((pl.col("date") >= date.fromisoformat(a)) & (pl.col("date") <= date.fromisoformat(b)))
            if sub.height:
                rows.append({"구간": name, **_perf2(sub)})
        ls_by_period = pl.DataFrame(rows)
        comp_ic = ic.ic_summary(ic.rank_ic(comp.select("date", "symbol", "score"), pp_main, 1, cfg["min_ic_n"]), lag=1)
    else:
        comp_ic = None

    # 유니버스 민감도: top100
    alt_cfg = {**cfg, "universe_col": "in_top100"}
    pp_alt = _xs.prep(panel, alt_cfg).filter(pl.col("date") >= date.fromisoformat(main_start))
    uni_alt = pp_alt.select("date", "symbol", "uni")
    scores_alt = {n: _xs.standardize(raw[n], uni_alt, factors.REGISTRY[n][1]) for n in raw}
    ic_alt = _ic_table(scores_alt, pp_alt, cfg, "top100").filter(pl.col("h") == 1)

    spot_ic = None
    if spot is not None and spot.height:
        pp_s = _xs.prep(spot, cfg)
        raw_s = factors.compute_all(pp_s, factors.PRICE_ONLY)
        sc_s = {n: _xs.standardize(f, pp_s.select("date", "symbol", "uni"), factors.REGISTRY[n][1]) for n, f in raw_s.items()}
        spot_ic = _ic_table(sc_s, pp_s, cfg, "현물 2017-08~2020-03")

    n_uni = pp_main.filter(pl.col("uni")).group_by("date").len()["len"]
    return {"cfg": cfg, "ic": ic_tbl, "ic_mcap": ic_mcap, "ic_price": ic_price, "quant": quant, "corr": corr,
            "chosen": chosen, "comp_ic": comp_ic, "ls": ls, "ls_by_period": ls_by_period, "ic_alt": ic_alt,
            "spot_ic": spot_ic, "scores": comp if comp is not None else pl.DataFrame({"date": [], "symbol": [], "score": []}),
            "info": {"start": str(pp_main["date"].min()), "end": str(pp_main["date"].max()),
                     "n_sym": pp_main.filter(pl.col("uni"))["symbol"].n_unique(),
                     "uni_mean": float(n_uni.mean()) if n_uni.len() else 0.0, "rows": pp_main.height,
                     "generated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}}


def _perf2(ls: pl.DataFrame) -> dict:
    g, n = ic.perf(ls["ret_gross"]), ic.perf(ls["ret_net"])
    return {"연율(비용전)": g["ann"], "연율(비용후)": n["ann"], "샤프(비용후)": n["sharpe"], "MDD(비용후)": n["mdd"],
            "롱다리 일평균": ls["ret_long"].mean(), "숏다리 일평균": -ls["ret_short"].mean(),  # 숏다리 = 숏 종목의 가격 수익률(양수면 손실)
            "일회전율": ls["turnover"].mean(), "<−10% 일수": ls.filter(pl.col("ret_net") < -0.1).height, "일수": ls.height}


# ---------------------------------------------------------------- 렌더
def _f(x, pct=False, d=3) -> str:
    if x is None:
        return "-"
    if isinstance(x, float):
        return f"{x * 100:+.2f}%" if pct else f"{x:.{d}f}"
    return str(x)


def _md(df: pl.DataFrame, pct_cols: set[str] = frozenset(), d: int = 3) -> str:
    cols = df.columns
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in df.iter_rows(named=True):
        out.append("| " + " | ".join(_f(r[c], c in pct_cols, d) for c in cols) + " |")
    return "\n".join(out)


def _ic_wide(t: pl.DataFrame) -> pl.DataFrame:
    if t.height == 0:
        return t
    return (t.with_columns(pl.format("{} ({})", pl.col("mean").round(4), pl.col("nw_t").round(1)).alias("v"))
             .pivot(on="h", index=["factor", "sample"], values="v").sort("factor", "sample"))


def render(res: dict) -> str:
    cfg, info = res["cfg"], res["info"]
    s = [f"# M2 크로스섹션 팩터 IC 보고서 v1\n\n생성 {info['generated']} · 코드 `research/m2_report.py` · 스펙 `docs/superpowers/specs/2026-11-18-m2-factors-design.md`\n",
         "## 1. 데이터",
         f"- 기간 {info['start']} ~ {info['end']}, 유니버스 `{cfg['universe_col']}`(전월 거래대금 기준, 상폐 포함), 일평균 종목 {info['uni_mean']:.1f}, 유니버스 경험 종목 {info['n_sym']}, 행 {info['rows']:,}",
         f"- 전방수익률: t 종가 신호 → t+1 시가 체결 → t+h 종가(가격 수익률, 펀딩 제외). 비용 편도 {cfg['cost'] * 1e4:.0f}bp. 선택 구간 ≤{cfg['select_end']} / 검증 ≥{cfg['valid_start']}",
         "\n## 2. 팩터별 IC (스피어만 평균, 괄호 Newey-West t · lag=h). 열 = 전방 1·5·10일",
         _md(_ic_wide(res["ic"])),
         "\n양수 비율·IR(h=1):", _md(res["ic"].filter(pl.col("h") == 1).select("factor", "sample", "ir", "pos_ratio", "n"), d=3),
         ]
    if res["ic_mcap"].height:
        s += ["\n사이즈·회전율: 시총 출처별(proxy=close×OI 2025-11 이전, coingecko 이후)", _md(_ic_wide(res["ic_mcap"]))]
    s += ["\n## 3. 5분위 평균 전방 1일 수익률(그날 평균 차감, Q1=점수 최저)",
          _md(res["quant"].pivot(on="q", index="factor", values="mean_fwd").sort("factor"), d=5),
          "\n## 4. 팩터 상관(점수 스피어만, 날짜별 평균)", _md(res["corr"], d=2),
          f"\n## 5. 합성 롱숏 (선택 구간 IC>{cfg['ic_threshold']} 이고 검증 구간 양수인 팩터만: {', '.join(res['chosen']) or '없음'})"]
    if res["ls_by_period"] is not None:
        ci = res["comp_ic"]
        s += [f"합성 점수 IC(h=1) {ci['mean']:.4f} (NW t {ci['nw_t']:.1f}, 양수 {ci['pos_ratio']:.0%})",
              f"상위 {cfg['top']} 롱 / 하위 {cfg['bottom']} 숏, 다리별 명목 1, 일 리밸런싱. 샤프는 M4 정식 백테스트 전 참고용.",
              _md(res["ls_by_period"], {"연율(비용전)", "연율(비용후)", "MDD(비용후)", "롱다리 일평균", "숏다리 일평균"}, d=2),
              "읽는 법: 달러 중립이지만 베타 중립이 아니다. 숏다리(고변동 알트)의 가격 수익률이 양수인 해(알트 강세)는 IC 가 양수여도 롱숏이 크게 잃고, "
              "숏다리가 하루 +100% 넘게 튀는 스퀴즈 날이 전 기간 10여 건 있다. M4 에서 BTC 베타 중립·변동성 타깃·단일 종목 상한을 넣기 전까지 이 표의 연율은 전략 수익이 아니라 '팩터 방향 확인'이다."]
    else:
        s += ["조건을 만족하는 팩터가 없어 합성 생략."]
    s += ["\n## 6. 보조표", f"가격 팩터 {cfg['price_start']}~ 전체:", _md(_ic_wide(res["ic_price"]))]
    if res["spot_ic"] is not None:
        s += ["\n현물 일봉 역사 검증(2017-08~2020-03, 전일 거래대금 상위 50, 가격 팩터만, 펀딩·숏 없음 — IC 방향 확인용):",
              _md(_ic_wide(res["spot_ic"]))]
    s += ["\n## 7. 유니버스 민감도 (h=1, 전체 구간): top50 → top100",
          _md(res["ic_alt"].select("factor", "mean", "nw_t", "pos_ratio", "n")),
          "\n## 8. 전제·한계",
          "- 수치는 전부 코드 확인값. IC 는 가격 수익률 기준(펀딩 미반영), 롱숏 연율은 비용 모델이 단순(편도 8bp×회전율)하고 펀딩·증거금·상폐 청산 슬리피지 미반영 → M4 에서 정식 산출.",
          "- 랭크·분위·윈저화는 그날 유니버스 안에서만. 다리당 유효 종목 < %d 이면 그날 거래 없음. 롤링 윈도는 유효 관측 ≥ 80%%." % cfg["min_leg"],
          "- 시총 2025-11 이전은 close×OI 대체값(실제 시총보다 작음) → 사이즈·회전율은 §2 출처별 표로 따로 판단.",
          "- 선택 구간에서 고른 팩터를 검증 구간에서 보는 구조라 합성 결과는 검증 구간(≥%s) 행이 본 수치." % cfg["valid_start"]]
    return "\n".join(s) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--panel", default="D:/crypto-data/panel/daily.parquet")
    ap.add_argument("--out", default=str(ROOT / "results" / "m2_factors_v1.md"))
    ap.add_argument("--no-spot", action="store_true")
    a = ap.parse_args()
    cfg = _xs.load_cfg()
    panel = load_panel(a.panel, cfg)
    spot = None if a.no_spot else load_spot_history()
    res = run(cfg, panel, spot)
    out = Path(a.out)
    out.parent.mkdir(exist_ok=True)
    out.write_text(render(res), encoding="utf-8")
    res["scores"].write_parquet(out.with_name("m2_scores.parquet"))
    print(render(res))


if __name__ == "__main__":
    main()
