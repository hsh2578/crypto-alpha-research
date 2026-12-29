"""로그 베이시스(PERP3)와 저변동+펀딩 북을 같은 기간·지표로 비교한다.

기간: 2025-01-01~2026-11-26 에서 2025-12·2026-07 과 2026-06-29(지수가격 결측) 제외, 632일.
  2025-12·2026-07 은 체결 비용 측정·설계에 쓴 달이라 뺀다.
지표: 연율 = 합계/(일수/365), 샤프 = 국채 뺀 일 수익률 ×√365, t = Newey–West 시차 floor(4(n/100)^(2/9)).
국채: 연 수익률 2025년 4.21%·2026년 3.83% 를 해마다 일정하게 적용.
묶인 자본: 선물 증거금을 명목의 0.877배로 두고 자기자본 100% 를 상한. 나머지가 국채 이자.
비용: 하이퍼리퀴드 2026-07 실측(500ms), 자본 $10만. 주문을 $250 조각으로 나눔(s250)과 나누지 않음(full).
실행: python -m research.compare_637 perp3 | book <A|B|C|R> <s250|full> | report
"""
import json
import math
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import polars as pl

from research import perp3_fbas as P

OUT = Path("results/compare_637")
A, B = date(2025, 1, 1), date(2026, 11, 26)
RF = {2025: 0.0421, 2026: 0.0383}
MARGIN = 0.877
POL = {"A": "시장가", "B": "지정가", "C": "단순 규칙", "R": "강화학습"}


def keep(c="date"):
    d = pl.col(c)
    return d.is_between(A, B) & ~((d.dt.year() == 2025) & (d.dt.month() == 12)) & ~((d.dt.year() == 2026) & (d.dt.month() == 7)) & (d != date(2026, 6, 29))


def perp3():
    q0, s0 = P.q, P.spot_set
    since = int(datetime(2023, 12, 1).timestamp() * 1000)
    P.q = lambda ds, cols, s=since: q0(ds, cols, since)

    def spots():   # 2026-11 현물 일봉은 일부 종목만 받아져 있어 10-31 목록을 이어 쓴다
        s = s0()
        last = s.filter(pl.col("date") == date(2026, 10, 31)).select("spot")
        add = [last.with_columns(pl.lit(date(2026, 11, 1) + timedelta(days=i)).alias("date")) for i in range(28)]
        return pl.concat([s, *add]).unique()
    P.spot_set = spots
    P.INS, P.OOS = (datetime(2024, 12, 1), None), (None, datetime(2026, 11, 26, 23))
    P.CAPS = (1e5,)
    e = P.panel()
    p = P.simulate(e, P.curve())
    # 검사: 겹치는 구간은 기존 결과와 같아야 한다
    old = pl.read_parquet("results/perp3_fbas_8h.parquet").select("t", "tot", "turn", "n")
    j = p.filter(pl.col("t") >= datetime(2025, 1, 1)).join(old, on="t", suffix="_o")
    print("겹침", j.height, "최대 차이", (j["tot"] - j["tot_o"]).abs().max(), "종목 수 차이", (j["n"] - j["n_o"]).abs().max())
    ent = e.filter(pl.col("w") != 0).sort("symbol", "t").with_columns(
        (((pl.col("t") - pl.col("t").shift(1).over("symbol")) != timedelta(hours=8)).fill_null(True)
         | (pl.col("w").sign() != pl.col("w").shift(1).over("symbol").sign())).alias("new")) \
        .group_by("t").agg(pl.col("new").sum().alias("entries"), pl.col("w").abs().sum().alias("gross"))
    p.join(ent, on="t").sort("t").write_parquet(OUT / "perp3.parquet")


def book(pol, sl):
    from backtest import xs_real
    from backtest.xs_book import load
    x, y = P.curve()[pol]
    xs_real.order_cost = lambda r, q: float(np.interp(min(q, 250) if sl == "s250" else q, x, y)) / 2 * 1e-4
    pp, sig = load()
    s0 = date(2024, 10, 1)
    orders = []
    df = xs_real.tranche(sig["저변동+펀딩"].filter(pl.col("date") >= s0), pp.filter(pl.col("date") >= s0), 1e5, start=s0, orders=orders)
    o = pl.DataFrame(orders, infer_schema_length=None).filter((pl.col("w_new") != 0) & (pl.col("w_old") * pl.col("w_new") <= 0))
    df = df.join(o.group_by("date").len("entries"), on="date", how="left").with_columns(
        pl.col("entries").fill_null(0), (pl.col("date") + timedelta(days=1)).alias("date"))   # 행 d 의 손익은 d+1 일에 난다
    df.sort("date").write_parquet(OUT / f"book_{pol}_{sl}.parquet")


def nw(x):
    n = len(x)
    L = math.floor(4 * (n / 100) ** (2 / 9))
    e = x - x.mean()
    v = (e @ e) / n + 2 * sum((1 - k / (L + 1)) * (e[k:] @ e[:-k]) / n for k in range(1, L + 1))
    return float(x.mean() / math.sqrt(v / n))


def metrics(d, per_day):
    """d: date, gain(비용 전), cost, gross, entries. per_day = 하루 구간 수."""
    d = d.with_columns(pl.col("date").dt.year().replace_strict(RF, return_dtype=pl.Float64).alias("rf") / 365 / per_day,
                       (pl.col("gross") * MARGIN).clip(upper_bound=1.0).alias("tied"))
    d = d.with_columns(((1 - pl.col("tied")) * pl.col("rf")).alias("int")).with_columns((pl.col("gain") - pl.col("cost") + pl.col("int")).alias("net"))
    day = d.group_by("date").agg(pl.col("gain", "cost", "int", "net", "rf", "entries").sum(), pl.col("tied", "gross").mean()).sort("date")
    n = day.height
    yr = n / 365
    ex = (day["net"] - day["rf"]).to_numpy()
    nav = np.concatenate([[1], np.cumprod(1 + d["net"].to_numpy())])
    s = lambda c: day[c].sum() / yr * 100
    return {"일수": n, "비용 전": s("gain"), "비용": s("cost"), "이자": s("int"), "순수익": s("net"), "국채": s("rf"), "초과": ex.sum() / yr * 100,
            "t": nw(ex), "샤프": float(ex.mean()) / ex.std(ddof=1) * math.sqrt(365), "변동성": ex.std(ddof=1) * math.sqrt(365) * 100,
            "낙폭": (nav / np.maximum.accumulate(nav) - 1).min() * 100, "묶인 자본": day["tied"].mean() * 100, "총노출": day["gross"].mean(),
            "최대노출": day["gross"].max(), "거래": int(day["entries"].sum()), "초과 합계": ex.sum() * 100}


def report():
    res = {}
    p3 = pl.read_parquet(OUT / "perp3.parquet")
    old = pl.read_parquet("results/perp3_fbas_8h.parquet")   # 2026-07-01 까지는 perp3_fbas_v1 과 같은 값을 쓴다
    cols = ["t", "tot"] + [c for c in p3.columns if c.startswith("c_")]
    cut = old["t"].max()
    p3 = pl.concat([old.select(cols), p3.filter(pl.col("t") > cut).select(cols)]).join(p3.select("t", "gross", "entries"), on="t").with_columns(pl.col("t").dt.date().alias("date"))
    for sl in ("s250", "full"):
        for k in POL:
            c = f"c_{k}_100000" + ("_s250" if sl == "s250" else "")
            for nm, df, pd in (("로그", p3.select("date", pl.col("tot").alias("gain"), pl.col(c).alias("cost"), "gross", "entries"), 3),
                               ("북", pl.read_parquet(OUT / f"book_{k}_{sl}.parquet").with_columns((pl.col("r") + pl.col("cost")).alias("gain")), 1)):
                df = df.filter(keep())
                for lab, f in (("2025", pl.col("date").dt.year() == 2025), ("2026", pl.col("date").dt.year() == 2026), ("종합", pl.lit(True))):
                    res[f"{nm}|{sl}|{k}|{lab}"] = metrics(df.filter(f), pd)
    (OUT / "metrics.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for sl in ("s250", "full"):
        for lab in ("2025", "2026", "종합"):
            print(f"\n[{sl}] {lab} 강화학습: 로그 / 북")
            a, b = res[f"로그|{sl}|R|{lab}"], res[f"북|{sl}|R|{lab}"]
            for k in a:
                print(f"  {k}: {a[k]:.2f} / {b[k]:.2f}")
        print("종합 방법별 초과(t, 샤프)", {f"{nm} {POL[k]}": tuple(round(res[f'{nm}|{sl}|{k}|종합'][m], 2) for m in ("비용", "순수익", "초과", "t", "샤프")) for nm in ("로그", "북") for k in POL})


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    {"perp3": perp3, "book": book, "report": report}[sys.argv[1]](*sys.argv[2:])
