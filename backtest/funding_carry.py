"""펀딩 캐리 v1 백테스트: 현물 롱 1 + USDT 무기한 숏 1 (레버리지 1배), 펀딩 수취가 수익원.

규칙은 config/funding_carry.yaml. 데이터는 D:/crypto-data (펀딩 원본, 패널 일봉, 현물 일봉, 월별 유니버스).
- 판단은 t일 24:00 UTC 까지의 데이터, 체결은 t+1 일 00:00 봉 시가 (룩어헤드 금지)
- 펀딩 귀속: 정산 시각 ts 의 수취분은 (ts−1ms) 가 속한 날의 보유자 → 00:00 정산은 전날 보유분
- 손익 = 펀딩(숏 수취) + 베이시스 변동(현물 수익 − 선물 수익) − 수수료, 수익률 = 손익 / 자본
- 상폐: 마지막 유효 종가에 강제 청산 + 슬리피지 2배

python -m backtest.funding_carry [--config config/funding_carry.yaml]  → results/funding_carry_v1.md
"""
from __future__ import annotations

import argparse
import itertools
import math
from datetime import date, timedelta
from pathlib import Path

import duckdb
import polars as pl
import yaml

ROOT = Path(__file__).resolve().parents[1]
DAY = 86_400_000
DEFAULT = {"capital": 1.0, "n_slots": 5, "top_n": 30, "entry_ann": 0.08, "exit_ann": 0.02, "neg_exits": 2,
           "fee_entry": 0.0021, "fee_exit": 0.0021, "delist_extra_slip": 0.0006, "liq_warn": 0.8, "start": "2020-01-01"}


# ---------- 데이터 준비 ----------
def daily_funding(raw: pl.DataFrame) -> pl.DataFrame:
    """정산별 원본(symbol, ts, funding_rate) → 보유일 기준 일별 합·마지막 정산·연속 음수 횟수·7일 평균 연율."""
    f = raw.sort("symbol", "ts").with_columns(
        pl.from_epoch((pl.col("ts") - 1) // DAY, time_unit="d").alias("date"),
        (pl.col("funding_rate") >= 0).cast(pl.Int32).cum_sum().over("symbol").alias("grp"))
    # 음수 연속 횟수: 직전 비음수 정산 이후 누적. grp 가 0 이면 앞에 비음수가 없어 그룹 첫 행도 음수
    f = f.with_columns(
        pl.when(pl.col("funding_rate") < 0)
          .then(pl.col("ts").cum_count().over(["symbol", "grp"]) - (pl.col("grp") > 0).cast(pl.UInt32))
          .otherwise(0).alias("neg_streak"))
    d = (f.group_by("symbol", "date", maintain_order=True)
          .agg(pl.col("funding_rate").sum().alias("fund_day"), pl.col("funding_rate").last().alias("last_rate"),
               pl.col("neg_streak").last(), pl.len().alias("n_settle")))
    return d.with_columns((pl.col("fund_day").rolling_sum(7).over("symbol") / 7 * 365).alias("ann7"))


def load_data(cfg: dict, data_dir: str = "D:/crypto-data") -> tuple[pl.DataFrame, pl.DataFrame, pl.DataFrame]:
    fund = duckdb.sql(f"""select symbol, ts, funding_rate
                          from read_parquet('{data_dir}/raw/um_funding/**/*.parquet', hive_partitioning=true)""").pl()
    panel = pl.read_parquet(f"{data_dir}/panel/daily.parquet", columns=["date", "symbol", "base", "open", "close", "quote_volume", "listed"])
    # 현물은 패널의 spot_close 대신 원본에서 직접(패널이 현물 수집 전에 만들어졌으면 전부 null — 11/18 실측)
    spot = duckdb.sql(f"""select epoch_ms(ts)::date as date, symbol as spot_symbol, open as spot_open, close as spot_close
                          from read_parquet('{data_dir}/raw/spot_klines_1d/**/*.parquet', hive_partitioning=true)
                          where symbol like '%USDT'""").pl()
    px = (panel.with_columns((pl.col("base") + "USDT").alias("spot_symbol"))
          .join(spot, on=["date", "spot_symbol"], how="left").drop("base", "spot_symbol")
          .filter(pl.col("date") >= date.fromisoformat(cfg["start"])))
    uni = pl.read_parquet(f"{data_dir}/meta/universe_monthly.parquet").select("month", "symbol", "rank")
    return daily_funding(fund), px, uni


# ---------- 시뮬레이션 ----------
def simulate(fund: pl.DataFrame, px: pl.DataFrame, uni: pl.DataFrame, cfg: dict) -> tuple[pl.DataFrame, pl.DataFrame]:
    cap, k = cfg["capital"], cfg["n_slots"]
    notional = cap / (2 * k)  # 명목 100 당 자본 200
    fmap = {(r["date"], r["symbol"]): r for r in fund.iter_rows(named=True)}
    pmap = {(r["date"], r["symbol"]): r for r in px.iter_rows(named=True)}
    umap: dict[str, set[str]] = {}
    for r in uni.filter(pl.col("rank") <= cfg["top_n"]).iter_rows(named=True):
        umap.setdefault(r["month"], set()).add(r["symbol"])
    dates = sorted(px["date"].unique().to_list())
    pos: dict[str, dict] = {}
    daily, trades = [], []

    def close_pos(sym: str, d: date, reason: str, fut_px: float | None, spot_px: float | None, extra_fee: float):
        p = pos.pop(sym)
        if fut_px is not None and spot_px is None:
            spot_px = p["spot_ref"] * fut_px / p["fut_ref"]  # 현물 공백일: 베이시스 변동 0
        basis = 0.0 if fut_px is None else p["N"] * (spot_px / p["spot_ref"] - fut_px / p["fut_ref"])
        fee = -p["N"] * (cfg["fee_exit"] + extra_fee)
        trades.append({"symbol": sym, "entry_date": p["entry_date"], "exit_date": d, "exit_reason": reason,
                       "days": (d - p["entry_date"]).days, "pnl": p["pnl"] + basis + fee})
        return basis, fee

    for i, d in enumerate(dates):
        prev = dates[i - 1] if i else None
        month = d.strftime("%Y-%m")
        funding = basis = fees = 0.0
        liq_warn = 0
        # 1) 청산 판단(전일 데이터) → 당일 시가 체결
        for sym in list(pos):
            sig, p = fmap.get((prev, sym)), pmap.get((d, sym))
            reason = None
            if p is None or not p["listed"] or p["open"] is None or not p["quote_volume"]:
                reason = "delisted"  # 거래량 0 = 상폐 뒤 좀비 캔들(DEGO 2026-04, 가격 고정) → 직전 종가 강제 청산
            elif sig is not None and sig["neg_streak"] >= cfg["neg_exits"]:
                reason = "neg_funding"
            elif sig is not None and sig["ann7"] is not None and sig["ann7"] < cfg["exit_ann"]:
                reason = "low_funding"
            elif sym not in umap.get(month, set()):
                reason = "universe"
            if reason == "delisted":
                b, f = close_pos(sym, d, reason, None, None, cfg["delist_extra_slip"])
            elif reason:
                b, f = close_pos(sym, d, reason, p["open"], p["spot_open"] or p["spot_close"], 0.0)
            else:
                continue
            basis += b
            fees += f
        # 2) 진입: 빈 슬롯에 전일 기준 적격 종목을 7일 평균 펀딩 순으로
        free = k - len(pos)
        if free > 0 and prev is not None:
            cands = []
            for sym in umap.get(month, set()) - set(pos):
                sig, p = fmap.get((prev, sym)), pmap.get((d, sym))
                if (sig and sig["ann7"] is not None and sig["ann7"] >= cfg["entry_ann"] and sig["last_rate"] > 0
                        and p and p["listed"] and p["open"] and p["spot_open"] and p["quote_volume"]):
                    cands.append((sig["ann7"], sym))
            for _, sym in sorted(cands, reverse=True)[:free]:
                p = pmap[(d, sym)]
                pos[sym] = {"N": notional, "fut_ref": p["open"], "spot_ref": p["spot_open"], "fut_entry": p["open"],
                            "entry_date": d, "pnl": 0.0}
                fees -= notional * cfg["fee_entry"]
        # 3) 보유분 일일 평가: 펀딩 수취 + 베이시스 mark-to-market
        for sym, p in pos.items():
            px_d, sig_d = pmap[(d, sym)], fmap.get((d, sym))
            fd = p["N"] * (sig_d["fund_day"] if sig_d else 0.0)
            # 현물 공백일: 베이시스 변동 0 (현물이 선물과 같이 움직였다고 봄). 현물 레그를 멈추면 숏만 남아 가짜 손실(11/18 실측)
            sc = px_d["spot_close"] if px_d["spot_close"] is not None else p["spot_ref"] * px_d["close"] / p["fut_ref"]
            bd = p["N"] * (sc / p["spot_ref"] - px_d["close"] / p["fut_ref"])
            p["fut_ref"], p["spot_ref"] = px_d["close"], sc
            p["pnl"] += fd + bd
            funding += fd
            basis += bd
            if px_d["close"] / p["fut_entry"] - 1 > cfg["liq_warn"]:
                liq_warn += 1
        pnl = funding + basis + fees
        daily.append({"date": d, "n_pos": len(pos), "funding": funding, "basis": basis, "fees": fees,
                      "pnl": pnl, "ret": pnl / cap, "liq_warn": liq_warn})
    for sym in list(pos):  # 마지막 날 보유분은 평가손익만 (청산 안 함)
        p = pos[sym]
        trades.append({"symbol": sym, "entry_date": p["entry_date"], "exit_date": None, "exit_reason": "open",
                       "days": (dates[-1] - p["entry_date"]).days, "pnl": p["pnl"]})
    tschema = {"symbol": pl.Utf8, "entry_date": pl.Date, "exit_date": pl.Date, "exit_reason": pl.Utf8,
               "days": pl.Int64, "pnl": pl.Float64}
    return pl.DataFrame(daily), pl.DataFrame(trades, schema=tschema)


# ---------- 성과 ----------
def metrics(daily: pl.DataFrame) -> dict:
    if daily.is_empty():
        return {"ann_return": 0.0, "sharpe": 0.0, "mdd": 0.0, "pos_month_ratio": 0.0, "days": 0, "no_pos_ratio": 1.0}
    r = daily["ret"]
    eq = (1 + r).cum_prod()
    mdd = float((eq / eq.cum_max() - 1).min())
    years = daily.height / 365
    cagr = float(eq[-1]) ** (1 / years) - 1 if years > 0 else 0.0
    sd = float(r.std()) if daily.height > 1 else 0.0
    sharpe = float(r.mean()) / sd * math.sqrt(365) if sd > 0 else 0.0
    monthly = (daily.with_columns(pl.col("date").dt.strftime("%Y-%m").alias("ym"))
               .group_by("ym").agg(((1 + pl.col("ret")).product() - 1).alias("ret")).sort("ym"))
    return {"ann_return": cagr, "sharpe": sharpe, "mdd": mdd, "days": daily.height,
            "pos_month_ratio": float((monthly["ret"] > 0).mean()) if monthly.height else 0.0,
            "no_pos_ratio": float((daily["n_pos"] == 0).mean()), "monthly": monthly,
            "funding": float(daily["funding"].sum()), "basis": float(daily["basis"].sum()),
            "fees": float(daily["fees"].sum()), "liq_warn_days": int((daily["liq_warn"] > 0).sum())}


def _pct(x: float) -> str:
    return f"{x * 100:+.1f}%"


def report(cfg: dict, base_daily: pl.DataFrame, trades: pl.DataFrame, sens: list[dict], cost2: dict) -> str:
    m = metrics(base_daily)
    usd, krw = cfg["usd_capital"], cfg["krw_per_usd"]
    money = lambda x: f"${x * usd:,.0f} ({x * usd * krw / 1e4:,.0f}만원)"  # noqa: E731  — x 는 자본 대비 비율
    L = [f"# 펀딩 캐리 v1 백테스트 ({base_daily['date'].min()} ~ {base_daily['date'].max()})", "",
         f"규칙 `config/funding_carry.yaml`: 상위 {cfg['top_n']} 중 현물 보유, 7일 평균 펀딩 연율 ≥ {_pct(cfg['entry_ann'])} 진입 / "
         f"< {_pct(cfg['exit_ann'])} 또는 음수 {cfg['neg_exits']}회 청산, {cfg['n_slots']}종목 동일가중, 현물 1 + 선물 숏 1(자본 = 명목×2). "
         f"수수료 왕복 {_pct(cfg['fee_entry'] + cfg['fee_exit'])}(명목 기준). 자본 ${usd:,} = {usd * krw / 1e4:,.0f}만원 가정.", "",
         "## 1. 전체 성과", "",
         "| 지표 | 값 |", "|---|---|",
         f"| 연환산 수익률(CAGR) | {_pct(m['ann_return'])} |", f"| 샤프(일 수익률, √365) | {m['sharpe']:.2f} |",
         f"| MDD | {_pct(m['mdd'])} |", f"| 월 양수 비율 | {m['pos_month_ratio'] * 100:.0f}% |",
         f"| 포지션 없는 날 비율 | {m['no_pos_ratio'] * 100:.0f}% |",
         f"| 누적 손익 | {money(float(base_daily['pnl'].sum()))} |", ""]
    L += ["## 2. 구간별", "", "| 구간 | CAGR | 샤프 | MDD | 포지션 없는 날 | 누적 손익 |", "|---|---|---|---|---|---|"]
    for name, (a, b) in cfg["periods"].items():
        sub = base_daily.filter((pl.col("date") >= date.fromisoformat(a)) & (pl.col("date") <= date.fromisoformat(b)))
        if sub.is_empty():
            continue
        pm = metrics(sub)
        L.append(f"| {name} | {_pct(pm['ann_return'])} | {pm['sharpe']:.2f} | {_pct(pm['mdd'])} | "
                 f"{pm['no_pos_ratio'] * 100:.0f}% | {money(float(sub['pnl'].sum()))} |")
    L += ["", "## 3. 손익 분해 (자본 대비 누적)", "", "| 항목 | 기여 |", "|---|---|",
          f"| 펀딩 수취 | {_pct(m['funding'])} |", f"| 베이시스 변동 | {_pct(m['basis'])} |", f"| 수수료·슬리피지 | {_pct(m['fees'])} |", ""]
    closed = trades.filter(pl.col("exit_date").is_not_null())
    months = max(1, base_daily.height / 30.4)
    L += ["## 4. 거래 통계", "", "| 항목 | 값 |", "|---|---|",
          f"| 진입 횟수 | {trades.height} (월평균 {trades.height / months:.1f}) |",
          f"| 평균 보유 기간 | {closed['days'].mean() or 0:.0f}일 |" if closed.height else "| 평균 보유 기간 | - |",
          f"| 청산 사유 | {dict(closed.group_by('exit_reason').len().iter_rows()) if closed.height else {}} |",
          f"| 숏 레그 +{cfg['liq_warn'] * 100:.0f}% 초과(청산 근접) 일수 | {m['liq_warn_days']} |", ""]
    L += ["## 5. 민감도 (CAGR / 샤프 / MDD)", "", "| 진입 | 청산 | 종목 수 | CAGR | 샤프 | MDD | 포지션 없는 날 |", "|---|---|---|---|---|---|---|"]
    for s in sens:
        L.append(f"| {_pct(s['entry_ann'])} | {_pct(s['exit_ann'])} | {s['n_slots']} | {_pct(s['ann_return'])} | "
                 f"{s['sharpe']:.2f} | {_pct(s['mdd'])} | {s['no_pos_ratio'] * 100:.0f}% |")
    L += ["", "## 6. 비용 2배 스트레스", "",
          f"CAGR {_pct(cost2['ann_return'])}, 샤프 {cost2['sharpe']:.2f}, MDD {_pct(cost2['mdd'])}", "",
          "## 7. 월별 수익률", "", "| 월 | 수익률 |", "|---|---|"]
    L += [f"| {ym} | {_pct(r)} |" for ym, r in m["monthly"].iter_rows()]
    L += ["", "## 전제·한계",
          "- 판단은 전일 24:00 UTC 데이터, 체결은 당일 00:00 봉 시가(선물 시가·현물 시가). 베이시스는 현물 종가 − 선물 종가로 일일 평가.",
          "- 펀딩 귀속: 정산 시각의 수취분은 그 직전까지의 보유자(00:00 정산 → 전날 보유분). 종목별 정산 주기(8h/4h/1h) 그대로 합산.",
          "- 청산 이벤트·거래소 장애·증거금 이체 비용은 반영하지 않음. 숏 레그 청산 근접 일수(4절)로 위험만 표시.",
          "- 2024년 이전 유니버스는 전월 거래대금 순위(상폐 포함, 생존편향 없음). 현물 시가가 없는 날은 진입하지 않음."]
    return "\n".join(L)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=str(ROOT / "config/funding_carry.yaml"))
    ap.add_argument("--out", default=str(ROOT / "results/funding_carry_v1.md"))
    a = ap.parse_args()
    cfg = {**DEFAULT, **yaml.safe_load(Path(a.config).read_text(encoding="utf-8"))}
    fund, px, uni = load_data(cfg)
    daily, trades = simulate(fund, px, uni, cfg)
    sens = []
    for e, x, n in itertools.product(cfg["sensitivity"]["entry_ann"], cfg["sensitivity"]["exit_ann"], cfg["sensitivity"]["n_slots"]):
        d, _ = simulate(fund, px, uni, {**cfg, "entry_ann": e, "exit_ann": x, "n_slots": n})
        sens.append({"entry_ann": e, "exit_ann": x, "n_slots": n, **{k: v for k, v in metrics(d).items() if k != "monthly"}})
    d2, _ = simulate(fund, px, uni, {**cfg, "fee_entry": cfg["fee_entry"] * 2, "fee_exit": cfg["fee_exit"] * 2})
    md = report(cfg, daily, trades, sens, metrics(d2))
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(md, encoding="utf-8")
    daily.write_parquet(out.with_suffix(".daily.parquet"))
    trades.write_parquet(out.with_suffix(".trades.parquet"))
    m = metrics(daily)
    print(f"CAGR {_pct(m['ann_return'])} sharpe {m['sharpe']:.2f} MDD {_pct(m['mdd'])} trades {trades.height} -> {out}")


if __name__ == "__main__":
    main()
