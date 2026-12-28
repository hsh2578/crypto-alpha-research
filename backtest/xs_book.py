"""크로스섹션 시장중립 북 — 저변동 합성(M2) + 펀딩 신호, 베타 중립·변동성 타깃·숏 스퀴즈 손절.
참고: Robot Wealth "Quantifying and Combining Crypto Alphas"(알파 결합·회전 관리), BIS Crypto Carry(펀딩=혼잡도),
      Burggraf·Rudolf 2021(크립토 저변동 이상현상). 파라미터는 사전 고정(아래 상수), 선택 ≤2023 / 검증 ≥2024 분리 보고.

신호(t 종가까지): 저변동 합성 = M2 합성(turnover·ivol_30d·max_ret_30d, 유니버스 내 랭크 평균).
                  펀딩 = 당일 펀딩 합계(높을수록 숏). 최종 점수 = 저변동 합성 × (1−W_F) + 펀딩 × W_F.
구성(매주 월요일 종가): 상위 N 롱 / 하위 N 숏, 다리 안 1/변동성(30일) 가중, 종목당 다리의 CAP 상한.
  베타 중립: 60일 시장(상위 50 동일가중) 베타로 숏 다리 규모 = β_롱/β_숏 (0.5~2), 총 노출 2로 정규화.
  변동성 타깃: 리밸런싱 때 과거 60일 북 수익 변동성으로 배율 = min(LEV_MAX, VOL_T/실현변동성).
일 손익: Σ w(종가 수익률 − 펀딩) — 숏은 펀딩 수취. 비중은 리밸런싱 사이 고정(일 재조정 근사).
숏 손절: 장중 고가가 진입가 × (1+STOP) 이상 → 그 가격 + 1% 불리 체결로 청산, 다음 리밸런싱까지 비움.
상폐·거래 공백: 수익 0, 그 종목 청산. 비용: 회전율 × 편도(테이커 0.08% / 지정가 0.03%), 손절 체결은 테이커.
실행: python -m backtest.xs_book → results/xs_book_v1.md"""
from __future__ import annotations

import math
from datetime import date
from pathlib import Path

import polars as pl

import factors
from factors import _xs
from research import ic
from research.m2_report import PANEL_COLS

N, CAP, W_F, VOL_T, LEV_MAX, STOP, BETA_WIN = 10, 0.15, 0.3, 0.20, 2.0, 0.30, 60
LOWVOL = ["turnover", "ivol_30d", "max_ret_30d"]
PERIODS = [("전체", "2021-04-01", "2026-12-31"), ("선택 ≤2023", "2021-04-01", "2023-12-31"), ("검증 ≥2024", "2024-01-01", "2026-12-31"),
           ("2021", "2021-04-01", "2021-12-31"), ("2022", "2022-01-01", "2022-12-31"), ("2023", "2023-01-01", "2023-12-31"),
           ("2024", "2024-01-01", "2024-12-31"), ("2025", "2025-01-01", "2025-12-31"), ("2026", "2026-01-01", "2026-12-31")]


def load() -> tuple[pl.DataFrame, dict[str, pl.DataFrame]]:
    cfg = _xs.load_cfg()
    cols = list(dict.fromkeys(PANEL_COLS + ["funding_sum", "in_top50", "listed", "high", "low", "bd_bid_1pct_mean", "bd_ask_1pct_mean"]))
    pp = _xs.prep(pl.read_parquet("D:/crypto-data/panel/daily.parquet", columns=cols).filter(pl.col("date") >= date(2020, 6, 1)), cfg)
    pp = pp.sort("symbol", "date").with_columns(
        pl.col("ret").shift(-1).over("symbol").alias("r_next"),            # t+1 종가 수익률(null = 공백·이상치)
        pl.col("funding_sum").shift(-1).over("symbol").fill_null(0.0).alias("f_next"),
        pl.col("high").shift(-1).over("symbol").alias("h_next"),
        ((pl.col("date").shift(-1).over("symbol") - pl.col("date")).dt.total_days() == 1).alias("cont"))
    uni = pp.select("date", "symbol", "uni")
    raw = factors.compute_all(pp, LOWVOL)
    lv = _xs.composite({n: _xs.standardize(raw[n], uni, factors.REGISTRY[n][1]) for n in LOWVOL}).select("date", "symbol", "score")
    fu = _xs.standardize(pp.select("date", "symbol", pl.col("funding_sum").alias("value")), uni, -1)
    # 시장(상위 50 동일가중), 변동성·베타
    mkt = pp.filter(pl.col("uni")).group_by("date").agg(pl.col("ret").mean().alias("m")).sort("date")
    pp = pp.join(mkt, on="date", how="left").sort("symbol", "date").with_columns(
        (pl.col("ret").rolling_std(30, min_samples=24) * math.sqrt(365)).over("symbol").alias("vol"),
        pl.col("quote_volume").rolling_mean(30, min_samples=10).over("symbol").alias("adv"),
        (pl.min_horizontal("bd_bid_1pct_mean", "bd_ask_1pct_mean") * pl.col("close")).alias("depth1"),   # 1% 이내 한쪽 호가(USD, 작은 쪽)
        (pl.rolling_cov(pl.col("ret"), pl.col("m"), window_size=BETA_WIN, min_samples=40) /
         pl.col("m").rolling_var(BETA_WIN, min_samples=40)).over("symbol").alias("beta"))
    both = lv.join(fu, on=["date", "symbol"], how="inner", suffix="_f").with_columns(
        (pl.col("score") * (1 - W_F) + pl.col("score_f") * W_F).alias("score")).select("date", "symbol", "score")
    return pp, {"저변동만": lv, "저변동+펀딩": both, "펀딩만": fu}


def build(sc: pl.DataFrame, pp: pl.DataFrame, d: date, beta_neutral: bool, inv_vol: bool, n: int = N) -> dict[str, float]:
    x = (sc.filter(pl.col("date") == d).join(pp.filter(pl.col("date") == d).select("symbol", "vol", "beta", "uni", "close"), on="symbol")
           .filter(pl.col("uni") & pl.col("vol").is_not_null() & (pl.col("vol") > 0) & pl.col("beta").is_not_null()).sort("score"))
    if x.height < 2 * n:
        return {}
    w: dict[str, float] = {}
    legs = []
    for leg, sign in ((x.tail(n), 1.0), (x.head(n), -1.0)):
        raw = (1 / leg["vol"]) if inv_vol else pl.Series([1.0] * leg.height)
        ww = (raw / raw.sum()).clip(upper_bound=CAP)
        ww = ww / ww.sum()
        legs.append((leg["symbol"].to_list(), ww.to_list(), float((ww * leg["beta"]).sum()), sign))
    (ls_, lw, lb, _), (ss, sw, sb, _) = legs
    short_scale = min(2.0, max(0.5, lb / sb)) if beta_neutral and sb > 0 else 1.0
    tot = 1 + short_scale
    for s, v in zip(ls_, lw):
        w[s] = 2 * v / tot
    for s, v in zip(ss, sw):
        w[s] = w.get(s, 0.0) - 2 * v * short_scale / tot
    return w


def simulate(sc: pl.DataFrame, pp: pl.DataFrame, beta_neutral=True, inv_vol=True, vol_target=True, stop=True,
             cost=0.0008, start=date(2021, 4, 1), stop_lvl=STOP, stop_slip=0.01, wd=0, n=N, stop_fill: dict | None = None, events: list | None = None) -> pl.DataFrame:
    days = pp.filter(pl.col("date") >= start)
    by = {d: {r["symbol"]: r for r in g.iter_rows(named=True)} for (d,), g in days.group_by("date")}
    w: dict[str, float] = {}
    entry: dict[str, float] = {}
    hist: list[float] = []      # 배율 적용 전 북 수익(변동성 타깃 추정용)
    k = 1.0
    rows = []
    for d in sorted(by):
        info = by[d]
        c = 0.0
        if d.weekday() == wd:                                  # 기본 월요일 종가 리밸런싱
            nw = build(sc, pp, d, beta_neutral, inv_vol, n)
            if nw:
                if vol_target and len(hist) >= 40:
                    rv = pl.Series(hist[-60:]).std() * math.sqrt(365)
                    k = min(LEV_MAX, VOL_T / rv) if rv > 0 else 1.0
                nw = {s: v * (k if vol_target else 1.0) for s, v in nw.items()}
                c += sum(abs(nw.get(s, 0) - w.get(s, 0)) for s in set(nw) | set(w)) * cost
                for s in nw:
                    if s not in w or (w[s] > 0) != (nw[s] > 0):
                        entry[s] = info[s]["close"]
                w = nw
        # d → d+1 손익
        pnl = 0.0
        for s in list(w):
            r = info.get(s)
            if r is None or r["r_next"] is None or not r["cont"]:
                del w[s]                                       # 상폐·공백: 0, 청산
                continue
            if stop and w[s] < 0 and r["h_next"] is not None and r["h_next"] >= entry[s] * (1 + stop_lvl):
                lvl = entry[s] * (1 + stop_lvl)
                if events is not None:
                    events.append((s, d, lvl))
                fill = (stop_fill or {}).get((s, d))       # 1분봉으로 구한 체결가(없으면 기본 슬리피지)
                px = max(fill if fill else lvl * (1 + stop_slip), r["close"])
                pnl += w[s] * (px / r["close"] - 1)
                c += abs(w[s]) * 0.0008
                del w[s]
                continue
            pnl += w[s] * (r["r_next"] - r["f_next"])
        gross = pnl / k if (vol_target and k) else pnl
        hist.append(gross)
        rows.append({"date": d, "r": pnl - c, "cost": c, "gross": sum(abs(v) for v in w.values())})
    return pl.DataFrame(rows)


def stats(s: pl.DataFrame, btc: pl.DataFrame) -> list[str]:
    out = []
    for pn, a, b in PERIODS:
        x = s.filter(pl.col("date").is_between(date.fromisoformat(a), date.fromisoformat(b))).join(btc, on="date", how="left")
        if x.height < 20:
            continue
        p = ic.perf(x["r"])
        out.append(f"{pn}: {p['ann']:+.1%} / {p['sharpe']:.2f} / {p['mdd']:+.1%}")
    full = s.join(btc, on="date", how="left")
    corr = full.select(pl.corr("r", "btc")).item()
    worst = full["r"].min()
    return out + [f"BTC 상관 {corr:+.2f}, 최악 일 {worst:+.1%}, 평균 노출 {s['gross'].mean():.2f}, 연 비용 {s['cost'].mean() * 365:.1%}"]


def main() -> None:
    pp, sigs = load()
    btc = pp.filter(pl.col("symbol") == "BTCUSDT").select("date", pl.col("r_next").alias("btc"))
    md = ["# 크로스섹션 시장중립 북 v1", "", __doc__ or "", "",
          "형식: 구간: 연율 / 샤프 / MDD (총수익 = 가격 + 펀딩, 비용 차감)", ""]
    runs = [
        ("① 저변동만, 동일가중·달러중립·손절 없음 (M2 기준선, 주간)", "저변동만", dict(beta_neutral=False, inv_vol=False, vol_target=False, stop=False)),
        ("② + 베타 중립", "저변동만", dict(inv_vol=False, vol_target=False, stop=False)),
        ("③ + 역변동성 가중·종목 상한", "저변동만", dict(vol_target=False, stop=False)),
        ("④ + 숏 스퀴즈 손절", "저변동만", dict(vol_target=False)),
        ("⑤ + 변동성 타깃 20% (저변동 최종)", "저변동만", dict()),
        ("⑥ 저변동+펀딩 최종", "저변동+펀딩", dict()),
        ("⑦ 펀딩만 최종", "펀딩만", dict()),
    ]
    finals = {}
    for name, sig, kw in runs:
        for mode, c in (("테이커", 0.0008), ("지정가", 0.0003)):
            s = simulate(sigs[sig], pp, cost=c, **kw)
            md += [f"### {name} — {mode}", ""] + [f"- {l}" for l in stats(s, btc)] + [""]
            print(name, mode, stats(s, btc)[0], flush=True)
            if name.startswith(("⑤", "⑥")) and mode == "테이커":
                finals[name] = s
    s2 = simulate(sigs["저변동+펀딩"], pp, cost=0.0016)
    md += ["### 민감도: ⑥ 비용 2배(편도 0.16%)", ""] + [f"- {l}" for l in stats(s2, btc)] + [""]
    for nm, s in finals.items():
        s.write_parquet(f"results/xs_book_{nm[:1]}.parquet")
    Path("results/xs_book_v1.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
