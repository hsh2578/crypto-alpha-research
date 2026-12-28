"""심볼/일 파티션 데이터셋(um_metrics 150만 파일, um_bookdepth 35만 파일)을 **심볼별로** 일 집계해 panel/agg/<dataset>_daily.parquet 에 증분 저장.
panel.build_daily 가 raw 전체를 한 번에 집계하면 파일 메타데이터만으로 메모리가 터진다(11/18 두 번 kill). 심볼 하나씩 읽으면 메모리가 수십 MB 로 묶인다.
증분: 심볼별 기존 최대 date 보다 큰 날짜 파일만 읽는다(파일명 date=YYYY-MM-DD 로 판별).
실행: python -m collectors.agg_daily [um_metrics|um_bookdepth] [--full]"""
from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

import duckdb
import polars as pl

from collectors.common import data_dir

# dataset → (집계 SQL; {src} 에 read_parquet 목록이 들어감), 출력 열은 panel.build_daily 의 raw 조인과 동일
SQL = {
    "um_metrics": """
        select epoch_ms(ts)::date as date, symbol,
               arg_max(oi, ts) filter (where oi is not null) as oi_close,
               arg_max(oi_value, ts) filter (where oi_value is not null) as oi_value_close,
               arg_max(global_ls_account, ts) filter (where global_ls_account is not null) as global_ls_account_close,
               arg_max(top_ls_account, ts) filter (where top_ls_account is not null) as top_ls_account_close,
               arg_max(top_ls_position, ts) filter (where top_ls_position is not null) as top_ls_position_close,
               avg(taker_ls_vol) as taker_ls_vol_mean
        from {src} group by 1, 2""",
    "um_bookdepth": """
        with w as (
            select ts, symbol,
                   max(case when pct = -1.0 then depth end) as b1, max(case when pct = 1.0 then depth end) as a1,
                   max(case when pct = -5.0 then depth end) as b5, max(case when pct = 5.0 then depth end) as a5
            from {src} group by 1, 2)
        select epoch_ms(ts)::date as date, symbol, avg(b1) as bd_bid_1pct_mean, avg(a1) as bd_ask_1pct_mean,
               avg((b1 - a1) / nullif(b1 + a1, 0)) as bd_imb_1pct_mean,
               avg((b5 - a5) / nullif(b5 + a5, 0)) as bd_imb_5pct_mean
        from w group by 1, 2""",
}


def out_path(dataset: str) -> Path:
    return data_dir() / "panel" / "agg" / f"{dataset}_daily.parquet"


def _files(sym_dir: Path, after: date | None) -> list[str]:
    fs = []
    for f in sym_dir.glob("date=*.parquet"):
        d = date.fromisoformat(f.stem[5:])
        if after is None or d > after:
            fs.append(f.as_posix())
    return sorted(fs)


def build(dataset: str, full: bool = False, log=None) -> Path:
    root = data_dir() / "raw" / dataset
    out = out_path(dataset)
    old = pl.read_parquet(out) if out.exists() and not full else None
    last = ({r["symbol"]: r["date"] for r in old.group_by("symbol").agg(pl.col("date").max()).iter_rows(named=True)}
            if old is not None else {})
    con = duckdb.connect()
    con.sql("set memory_limit='2GB'")
    parts, dirs = [], sorted(p for p in root.glob("symbol=*") if p.is_dir())
    for i, sym_dir in enumerate(dirs):
        sym = sym_dir.name[7:]
        fs = _files(sym_dir, last.get(sym))
        if not fs:
            continue
        src = "read_parquet([" + ",".join(f"'{f}'" for f in fs) + "], union_by_name=true)"
        df = con.sql(SQL[dataset].format(src=src)).pl().with_columns(pl.lit(sym).alias("symbol"))
        parts.append(df)
        if log and (i % 50 == 0):
            print(f"{dataset} {i}/{len(dirs)} {sym} +{df.height}", file=log, flush=True)
    new = pl.concat(parts) if parts else None
    if new is None and old is None:
        raise RuntimeError(f"{dataset}: no data under {root}")
    res = pl.concat([x for x in (old, new) if x is not None], how="vertical_relaxed")
    res = res.unique(subset=["date", "symbol"], keep="last").sort("date", "symbol")
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp.parquet")
    res.write_parquet(tmp)
    tmp.replace(out)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("datasets", nargs="*", default=list(SQL))
    ap.add_argument("--full", action="store_true")
    a = ap.parse_args()
    for ds in a.datasets:
        p = build(ds, full=a.full, log=sys.stdout)
        print(ds, "->", p, pl.read_parquet(p).height, "rows", flush=True)


if __name__ == "__main__":
    main()
