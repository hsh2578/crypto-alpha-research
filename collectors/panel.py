"""raw → panel. 전략이 바로 읽는 날짜×종목 표. raw 에서 언제든 재생성 가능.

- panel/daily.parquet             (UTC 일 기준)
- panel/hourly/year=YYYY.parquet  (UTC 시간 기준)
아직 수집 전인 소스는 열만 만들고 값은 null (0 채우기 금지).
"""
from __future__ import annotations

import argparse
import os
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import polars as pl

from collectors.common import data_dir

DAILY_NULLS = {
    "funding_sum": pl.Float64, "funding_n": pl.Int32, "oi_close": pl.Float64, "oi_value_close": pl.Float64,
    "global_ls_account_close": pl.Float64, "top_ls_account_close": pl.Float64, "top_ls_position_close": pl.Float64,
    "taker_ls_vol_mean": pl.Float64, "bd_bid_1pct_mean": pl.Float64, "bd_ask_1pct_mean": pl.Float64,
    "bd_imb_1pct_mean": pl.Float64, "bd_imb_5pct_mean": pl.Float64, "mark_close": pl.Float64,
    "index_close": pl.Float64, "spot_close": pl.Float64, "spot_quote_volume": pl.Float64,
    "cg_mcap_usd": pl.Float64, "multiplier": pl.Int64, "liq_long_usd": pl.Float64, "liq_short_usd": pl.Float64,
    "ob_obi5_mean": pl.Float64, "ob_spread_bps_mean": pl.Float64, "in_top50": pl.Boolean, "in_top100": pl.Boolean,
    "first_date": pl.Date, "last_date": pl.Date, "base": pl.Utf8,
}
HOURLY_NULLS = {
    "mark_close": pl.Float64, "index_close": pl.Float64, "funding_rate": pl.Float64, "oi_last": pl.Float64,
    "global_ls_account_last": pl.Float64, "bd_imb_1pct_mean": pl.Float64, "ob_obi5_mean": pl.Float64,
    "liq_long_usd": pl.Float64, "liq_short_usd": pl.Float64,
}


def _glob(dataset: str) -> str:
    return (data_dir() / "raw" / dataset / "**/*.parquet").as_posix()


def _has(dataset: str) -> bool:
    d = data_dir() / "raw" / dataset
    return d.exists() and any(d.rglob("*.parquet"))


def _meta(name: str) -> pl.DataFrame | None:
    p = data_dir() / "meta" / f"{name}.parquet"
    return pl.read_parquet(p) if p.exists() else None


def _q(sql: str) -> pl.DataFrame:
    return duckdb.sql(sql).pl()


def _src(dataset: str, where: str = "") -> str:
    return f"read_parquet('{_glob(dataset)}', hive_partitioning=true, union_by_name=true) {where}"


def _join(base: pl.DataFrame, dataset: str, sql: str, on: list[str]) -> pl.DataFrame:
    if not _has(dataset):
        return base
    return base.join(_q(sql), on=on, how="left")


def _join_agg(base: pl.DataFrame, dataset: str, raw_sql: str) -> pl.DataFrame:
    agg = data_dir() / "panel" / "agg" / f"{dataset}_daily.parquet"
    if agg.exists():
        return base.join(pl.read_parquet(agg), on=["date", "symbol"], how="left")
    return _join(base, dataset, raw_sql, ["date", "symbol"])


def _fill_missing(df: pl.DataFrame, spec: dict[str, pl.DataType]) -> pl.DataFrame:
    return df.with_columns([pl.lit(None).cast(t).alias(c) for c, t in spec.items() if c not in df.columns])


def _write(df: pl.DataFrame, rel: str) -> Path:
    p = data_dir() / "panel" / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".parquet.tmp")
    df.write_parquet(tmp, compression="zstd")
    os.replace(tmp, p)
    return p


# ---------------------------------------------------------------- daily
def build_daily() -> Path:
    base = _q(f"""
        select epoch_ms(ts)::date as date, symbol, open, high, low, close, volume, quote_volume, trades,
               taker_buy_quote_volume,
               case when quote_volume > 0 then taker_buy_quote_volume / quote_volume end as taker_buy_ratio
        from {_src('um_klines_1d')}""")

    base = _join(base, "um_funding", f"""
        select epoch_ms(ts)::date as date, symbol, sum(funding_rate) as funding_sum, count(*)::int as funding_n
        from {_src('um_funding')} group by 1, 2""", ["date", "symbol"])

    # metrics·bookdepth 는 심볼/일 파티션(150만 파일) → 집계 파일(agg_daily)이 있으면 그걸 조인, 없으면 raw 전체 집계(소규모·테스트)
    base = _join_agg(base, "um_metrics", f"""
        select epoch_ms(ts)::date as date, symbol,
               arg_max(oi, ts) filter (where oi is not null) as oi_close,
               arg_max(oi_value, ts) filter (where oi_value is not null) as oi_value_close,
               arg_max(global_ls_account, ts) filter (where global_ls_account is not null) as global_ls_account_close,
               arg_max(top_ls_account, ts) filter (where top_ls_account is not null) as top_ls_account_close,
               arg_max(top_ls_position, ts) filter (where top_ls_position is not null) as top_ls_position_close,
               avg(taker_ls_vol) as taker_ls_vol_mean
        from {_src('um_metrics')} group by 1, 2""")

    base = _join_agg(base, "um_bookdepth", f"""
        with w as (
            select ts, symbol,
                   max(case when pct = -1.0 then depth end) as b1, max(case when pct = 1.0 then depth end) as a1,
                   max(case when pct = -5.0 then depth end) as b5, max(case when pct = 5.0 then depth end) as a5
            from {_src('um_bookdepth')} group by 1, 2)
        select epoch_ms(ts)::date as date, symbol, avg(b1) as bd_bid_1pct_mean, avg(a1) as bd_ask_1pct_mean,
               avg((b1 - a1) / nullif(b1 + a1, 0)) as bd_imb_1pct_mean,
               avg((b5 - a5) / nullif(b5 + a5, 0)) as bd_imb_5pct_mean
        from w group by 1, 2""")

    base = _join(base, "um_markprice_1h", f"""
        select epoch_ms(ts)::date as date, symbol, arg_max(close, ts) as mark_close
        from {_src('um_markprice_1h')} group by 1, 2""", ["date", "symbol"])
    base = _join(base, "um_indexprice_1h", f"""
        select epoch_ms(ts)::date as date, symbol, arg_max(close, ts) as index_close
        from {_src('um_indexprice_1h')} group by 1, 2""", ["date", "symbol"])

    sym = _meta("symbols")
    if sym is not None:
        base = base.join(sym.select("symbol", "base", "first_date", "last_date"), on="symbol", how="left")
    else:
        base = base.with_columns(pl.col("symbol").str.replace(r"USDT$", "").alias("base"))

    if _has("spot_klines_1d"):
        spot = _q(f"""select epoch_ms(ts)::date as date, symbol as spot_symbol, close as spot_close,
                             quote_volume as spot_quote_volume from {_src('spot_klines_1d')}""")
        base = (base.with_columns((pl.col("base") + "USDT").alias("spot_symbol"))
                .join(spot, on=["date", "spot_symbol"], how="left").drop("spot_symbol"))

    cg_map = _meta("coingecko_map")
    if _has("cg_mcap") and cg_map is not None:
        mc = _q(f"select epoch_ms(ts)::date as date, symbol, mcap_usd as cg_mcap_usd from {_src('cg_mcap')}")
        base = (base.join(mc, on=["date", "symbol"], how="left")
                .join(cg_map.select("symbol", "multiplier"), on="symbol", how="left"))

    base = _join(base, "ws_liquidations", f"""
        select epoch_ms(ts)::date as date, symbol,
               sum(case when side = 'SELL' then quote_qty end) as liq_long_usd,
               sum(case when side = 'BUY' then quote_qty end) as liq_short_usd
        from {_src('ws_liquidations')} group by 1, 2""", ["date", "symbol"])
    base = _join(base, "ws_orderbook_1m", f"""
        select epoch_ms(ts)::date as date, symbol, avg(obi5_mean) as ob_obi5_mean,
               avg(spread_bps_mean) as ob_spread_bps_mean
        from {_src('ws_orderbook_1m')} group by 1, 2""", ["date", "symbol"])

    um = _meta("universe_monthly")
    if um is not None:
        base = (base.with_columns(pl.col("date").dt.strftime("%Y-%m").alias("month"))
                .join(um.select("month", "symbol", "in_top50", "in_top100"), on=["month", "symbol"], how="left")
                .drop("month"))

    base = _fill_missing(base, DAILY_NULLS)
    base = base.with_columns(
        ((pl.col("mark_close") - pl.col("index_close")) / pl.col("index_close") * 1e4).alias("basis_bps"),
        # 시가총액은 계약 단위(1000PEPE 등)와 무관 → multiplier 를 곱하지 않는다. proxy 는 OI 명목가치(실제 시총보다 작음)
        pl.when(pl.col("cg_mcap_usd").is_not_null()).then(pl.col("cg_mcap_usd"))
          .otherwise(pl.col("close") * pl.col("oi_close")).alias("mcap_usd"),
        pl.when(pl.col("cg_mcap_usd").is_not_null()).then(pl.lit("coingecko"))
          .otherwise(pl.lit("proxy")).alias("mcap_source"),
        pl.when(pl.col("first_date").is_not_null())
          .then((pl.col("date") >= pl.col("first_date")) & (pl.col("date") <= pl.col("last_date")))
          .otherwise(True).alias("listed"),
        pl.col("in_top50").fill_null(False), pl.col("in_top100").fill_null(False),
    ).drop("cg_mcap_usd", "multiplier", "first_date", "last_date")
    cols = ["date", "symbol", "base", "open", "high", "low", "close", "volume", "quote_volume", "trades",
            "taker_buy_quote_volume", "taker_buy_ratio", "funding_sum", "funding_n", "oi_close", "oi_value_close",
            "global_ls_account_close", "top_ls_account_close", "top_ls_position_close", "taker_ls_vol_mean",
            "bd_bid_1pct_mean", "bd_ask_1pct_mean", "bd_imb_1pct_mean", "bd_imb_5pct_mean", "mark_close",
            "index_close", "basis_bps", "spot_close", "spot_quote_volume", "mcap_usd", "mcap_source",
            "liq_long_usd", "liq_short_usd", "ob_obi5_mean", "ob_spread_bps_mean", "in_top50", "in_top100", "listed"]
    return _write(base.select(cols).sort("date", "symbol"), "daily.parquet")


# ---------------------------------------------------------------- hourly
def build_hourly(year: int) -> Path:
    y0 = int(datetime(year, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
    y1 = int(datetime(year + 1, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
    rng = f"where ts >= {y0} and ts < {y1}"
    base = _q(f"""select ts, symbol, open, high, low, close, volume, quote_volume, taker_buy_quote_volume
                  from {_src('um_klines_1h', rng)}""")
    base = _join(base, "um_markprice_1h", f"select ts, symbol, close as mark_close from {_src('um_markprice_1h', rng)}",
                 ["ts", "symbol"])
    base = _join(base, "um_indexprice_1h", f"select ts, symbol, close as index_close from {_src('um_indexprice_1h', rng)}",
                 ["ts", "symbol"])
    base = _join(base, "um_funding", f"select ts, symbol, funding_rate from {_src('um_funding', rng)}", ["ts", "symbol"])
    base = _join(base, "um_metrics", f"""
        select ts - ts % 3600000 as ts, symbol, arg_max(oi, ts) as oi_last,
               arg_max(global_ls_account, ts) as global_ls_account_last
        from {_src('um_metrics', rng)} group by 1, 2""", ["ts", "symbol"])
    base = _join(base, "um_bookdepth", f"""
        with w as (select ts, symbol, max(case when pct = -1.0 then depth end) as b1,
                          max(case when pct = 1.0 then depth end) as a1
                   from {_src('um_bookdepth', rng)} group by 1, 2)
        select ts - ts % 3600000 as ts, symbol, avg((b1 - a1) / nullif(b1 + a1, 0)) as bd_imb_1pct_mean
        from w group by 1, 2""", ["ts", "symbol"])
    base = _join(base, "ws_orderbook_1m", f"""
        select ts - ts % 3600000 as ts, symbol, avg(obi5_mean) as ob_obi5_mean
        from {_src('ws_orderbook_1m', rng)} group by 1, 2""", ["ts", "symbol"])
    base = _join(base, "ws_liquidations", f"""
        select ts - ts % 3600000 as ts, symbol,
               sum(case when side = 'SELL' then quote_qty end) as liq_long_usd,
               sum(case when side = 'BUY' then quote_qty end) as liq_short_usd
        from {_src('ws_liquidations', rng)} group by 1, 2""", ["ts", "symbol"])
    base = _fill_missing(base, HOURLY_NULLS)
    cols = ["ts", "symbol", "open", "high", "low", "close", "volume", "quote_volume", "taker_buy_quote_volume",
            "mark_close", "index_close", "funding_rate", "oi_last", "global_ls_account_last", "bd_imb_1pct_mean",
            "ob_obi5_mean", "liq_long_usd", "liq_short_usd"]
    return _write(base.select(cols).sort("ts", "symbol"), f"hourly/year={year}.parquet")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--daily", action="store_true")
    ap.add_argument("--hourly", type=int, nargs="*", help="연도 목록")
    a = ap.parse_args()
    if a.daily or not a.hourly:
        p = build_daily()
        d = pl.read_parquet(p)
        print(f"daily: {d.height} rows, {d['symbol'].n_unique()} symbols, {d['date'].min()}..{d['date'].max()}, "
              f"mcap coingecko {(d['mcap_source']=='coingecko').mean():.0%}, {p.stat().st_size/1e6:.1f} MB", flush=True)
    for y in a.hourly or []:
        p = build_hourly(y)
        print(f"hourly {y}: {pl.read_parquet(p).height} rows, {p.stat().st_size/1e6:.1f} MB", flush=True)


if __name__ == "__main__":
    main()
