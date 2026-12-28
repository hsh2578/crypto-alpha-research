"""펀딩비를 '신호'로 — 크로스섹션 펀딩 팩터 간이 검증 (M3 선행, 상위 50, 2021-04 ~).
신호(t 일 펀딩 합계까지): f1 = 당일 펀딩, f7 = 7일 평균, fz = (f7 − 30일 평균)/30일 표준편차. 방향: 펀딩 높을수록 숏(sign −1).
평가: 가격 전방수익(fwd_1·fwd_5) IC, 그리고 '총수익' = fwd_1 − (t+1 일 펀딩) — 롱이 펀딩을 내고 숏이 받는 효과 포함.
롱숏: 점수 상위 10 롱(저펀딩) / 하위 10 숏(고펀딩), 다리별 명목 1, 총수익 기준. 일 리밸런싱 vs 주 1회(월요일) 리밸런싱.
비용: 회전율 × 편도 (테이커 0.08% / 지정가 0.03%). 베타: 동일가중 상위 50 수익률 대비 회귀 기울기.
실행: python -m research.funding_signal_quick"""
from __future__ import annotations

import polars as pl

from factors import _xs
from research import ic
from research.m2_report import PANEL_COLS

PERIODS = [("전체", "2021-04-01", "2026-12-31"), ("2021", "2021-04-01", "2021-12-31"), ("2022", "2022-01-01", "2022-12-31"),
           ("2023-24", "2023-01-01", "2024-12-31"), ("2025-26", "2025-01-01", "2026-12-31")]


def main() -> None:
    cfg = _xs.load_cfg()
    panel = pl.read_parquet("D:/crypto-data/panel/daily.parquet", columns=list(dict.fromkeys(PANEL_COLS + ["funding_sum", "in_top50", "listed"])))
    pp = _xs.prep(panel.filter(pl.col("date") >= pl.date(2020, 9, 1)), cfg)
    pp = pp.sort("symbol", "date").with_columns(
        pl.col("funding_sum").shift(-1).over("symbol").alias("f_next"))
    pp = pp.with_columns((pl.col("fwd_1") - pl.col("f_next").fill_null(0.0)).alias("tot_1"))
    f = pl.col("funding_sum")
    sig = pp.select("date", "symbol", f.alias("f1"),
                    f.rolling_mean(7, min_samples=6).over("symbol").alias("f7"),
                    ((f.rolling_mean(7, min_samples=6) - f.rolling_mean(30, min_samples=24)) / f.rolling_std(30, min_samples=24)).over("symbol").alias("fz"))
    pp = pp.filter(pl.col("date") >= pl.date(2021, 4, 1))
    tot = pp.with_columns(pl.col("tot_1").alias("fwd_1"))          # 롱숏·총수익 IC 용
    ew = pp.filter(pl.col("uni")).group_by("date").agg(pl.col("tot_1").mean().alias("mkt")).sort("date")

    out = ["# 펀딩 신호 크로스섹션 간이 검증", "", __doc__ or "", "", "## IC (h=1 가격 / h=5 가격 / h=1 총수익)", "",
           "| 신호 | 구간 | IC 가격 h1 | IC 가격 h5 | IC 총수익 h1 |", "|---|---|---|---|---|"]
    scores = {}
    for name in ("f1", "f7", "fz"):
        sc = _xs.standardize(sig.select("date", "symbol", pl.col(name).alias("value")), pp, -1)
        scores[name] = sc
        for pn, a, b in PERIODS:
            s = sc.filter(pl.col("date").is_between(pl.lit(a).str.to_date(), pl.lit(b).str.to_date()))
            v = [ic.ic_summary(ic.rank_ic(s, x, h), h) for x, h in ((pp, 1), (pp, 5), (tot, 1))]
            out.append(f"| {name} | {pn} | " + " | ".join(f"{r['mean']:+.4f} (t {r['nw_t']:.1f})" for r in v) + " |")
    out += ["", "## 롱숏 (총수익 = 가격 + 펀딩 수취/지급)", "",
            "| 신호 | 리밸런싱 | 체결 | 구간 | 연율 | 샤프 | MDD | 롱 일평균 | 숏 일평균 | 일회전 | 베타(시장) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for name in ("f7", "fz"):
        sc = scores[name]
        mondays = sc.filter(pl.col("date").dt.weekday() == 1).rename({"date": "d0"})
        weekly = (pp.select("date", "symbol").join(mondays, on="symbol").filter(
                     (pl.col("date") >= pl.col("d0")) & (pl.col("date") < pl.col("d0") + pl.duration(days=7))).select("date", "symbol", "score"))
        for rb, s in (("일", sc), ("주", weekly)):
            for mode, c in (("테이커", 0.0008), ("지정가", 0.0003)):
                ls = ic.ls_returns(s, tot, 10, 10, 5, c).join(ew, on="date", how="left")
                for pn, a, b in PERIODS:
                    x = ls.filter(pl.col("date").is_between(pl.lit(a).str.to_date(), pl.lit(b).str.to_date()))
                    p = ic.perf(x["ret_net"])
                    beta = x.select(pl.cov("ret_gross", "mkt") / pl.col("mkt").var()).item()
                    out.append(f"| {name} | {rb} | {mode} | {pn} | {p['ann']:+.1%} | {p['sharpe']:.2f} | {p['mdd']:+.1%} | "
                               f"{x['ret_long'].mean():+.3%} | {x['ret_short'].mean():+.3%} | {x['turnover'].mean():.2f} | {beta:+.2f} |")
    text = "\n".join(out)
    open("results/funding_signal_quick.md", "w", encoding="utf-8").write(text)
    print(text)


if __name__ == "__main__":
    main()
