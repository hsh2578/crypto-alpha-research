"""종목 이력(meta/symbols)과 월별 유니버스(meta/universe_monthly).

- symbols: raw/um_klines_1d 에 있는 종목의 첫·마지막 거래일 + exchangeInfo 상태·계약 종류. 상폐 포함.
- universe_monthly: 전월 quote_volume 합 기준 순위. 규칙(근거: research/universe_criteria.md)
  1) USDT 무기한, 코인 기초자산만 — 주식·FX·상품 토큰(TRADIFI_PERPETUAL)·지수 제외
  2) 스테이블코인·금 페그 토큰 제외(EXCLUDE_BASES)
  3) 전월 20일 이상 거래 + 월 시작일 기준 상장 30일 이상(MIN_AGE_DAYS)
  4) 생존편향 방지: 상폐 종목도 상폐 전 달까지는 들어간다. 시총 하한은 두지 않는다(민감도 분석에서만).
"""
from __future__ import annotations

import os
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import duckdb
import polars as pl
import requests

from collectors.common import data_dir

FAPI = "https://fapi.binance.com"
# 스테이블코인·법정화폐/금 페그 (가격이 안 움직여 크로스섹션 팩터를 망친다). 바이낸스 선물에 실제 있는 것 + 상장 가능성 있는 것
EXCLUDE_BASES = {"USDC", "BUSD", "TUSD", "FDUSD", "USDP", "DAI", "FRAX", "USDE", "USD1", "EUR", "AEUR", "PAXG", "XAUT"}
MIN_AGE_DAYS = 30  # 상장 직후 가격은 노이즈(Robot Wealth 30일 롤링과 동일 효과, opencryptopricing 는 0/26/52주 민감도)


def fetch_exchange_info() -> dict:
    r = requests.get(f"{FAPI}/fapi/v1/exchangeInfo", timeout=30)
    r.raise_for_status()
    return r.json()


def _klines_glob() -> str:
    return (data_dir() / "raw/um_klines_1d/**/*.parquet").as_posix()


def _meta_path(name: str) -> Path:
    p = data_dir() / "meta" / f"{name}.parquet"
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def _write(df: pl.DataFrame, name: str) -> pl.DataFrame:
    p = _meta_path(name)
    tmp = p.with_suffix(".parquet.tmp")
    df.write_parquet(tmp, compression="zstd")
    os.replace(tmp, p)
    return df


def build_symbols() -> pl.DataFrame:
    # 아카이브는 상폐 뒤에도 거래량 0 캔들을 몇 년씩 발행한다(FTT 2022-11 상폐 → 2026-10 까지 캔들). 거래량>0 인 날만 산다
    span = duckdb.sql(f"""
        select symbol,
               min((make_date(1970,1,1) + to_days((ts // 86400000)::int))::date) as first_date,
               max((make_date(1970,1,1) + to_days((ts // 86400000)::int))::date) as last_date
        from read_parquet('{_klines_glob()}', hive_partitioning=true)
        where volume > 0
        group by 1
    """).pl()
    info = {s["symbol"]: s for s in fetch_exchange_info()["symbols"]}
    spot_dir = data_dir() / "raw/spot_klines_1d"
    today = datetime.now(timezone.utc).date()
    rows = []
    for r in span.iter_rows(named=True):
        s, i = r["symbol"], info.get(r["symbol"], {})
        base = i.get("baseAsset") or (s[:-4] if s.endswith("USDT") else s)
        status = i.get("status", "DELISTED")
        rows.append({
            "symbol": s, "base": base, "quote": i.get("quoteAsset", "USDT"),
            "first_date": r["first_date"], "last_date": r["last_date"],
            "delisted": bool(r["last_date"] < today - timedelta(days=3) and status != "TRADING"),
            "onboard_ts": i.get("onboardDate"), "delivery_ts": i.get("deliveryDate"), "status": status,
            # 상폐 종목은 exchangeInfo 에 없음 → 코인 무기한으로 본다(전통자산 토큰 선물은 2026년 시작이라 상폐분에 없음)
            "contract_type": i.get("contractType", "PERPETUAL"), "underlying_type": i.get("underlyingType", "COIN"),
            "has_spot": (spot_dir / f"symbol={base}USDT").exists(),
            "coingecko_id": None,
        })
    df = pl.DataFrame(rows, schema_overrides={"coingecko_id": pl.Utf8, "onboard_ts": pl.Int64,
                                              "delivery_ts": pl.Int64}).sort("symbol")
    return _write(df, "symbols")


def build_monthly(top_ns: tuple[int, ...] = (50, 100)) -> pl.DataFrame:
    sym = pl.read_parquet(_meta_path("symbols")).select("symbol", "base", "first_date", "last_date",
                                                        "contract_type", "underlying_type")
    monthly = duckdb.sql(f"""
        with d as (
            select symbol, strftime((make_date(1970,1,1) + to_days((ts // 86400000)::int))::date, '%Y-%m') as ym,
                   quote_volume
            from read_parquet('{_klines_glob()}', hive_partitioning=true)
        )
        select symbol, ym, sum(quote_volume) as qv, count(*) filter (where quote_volume > 0) as days  -- 좀비 캔들 제외
        from d group by 1, 2
    """).pl()
    # 전월 → 당월 매핑
    monthly = monthly.with_columns(
        (pl.col("ym").str.to_date("%Y-%m").dt.offset_by("1mo").dt.strftime("%Y-%m")).alias("month"))
    um = (monthly.filter((pl.col("days") >= 20) & pl.col("symbol").str.ends_with("USDT"))  # USDC 페어 제외
          .join(sym, on="symbol", how="left")
          .with_columns(pl.col("month").str.to_date("%Y-%m").alias("month_start"))
          .filter(pl.col("last_date") >= pl.col("month_start"))  # 월 시작 전 상폐 제외
          .filter((pl.col("contract_type") == "PERPETUAL") & (pl.col("underlying_type") == "COIN"))  # 주식·FX·상품·지수 제외
          .filter(~pl.col("base").is_in(EXCLUDE_BASES))  # 스테이블·금 페그 제외
          .filter((pl.col("month_start") - pl.col("first_date")).dt.total_days() >= MIN_AGE_DAYS)  # 상장 30일 미만 제외
          .rename({"qv": "prev_month_quote_volume"})
          .with_columns(pl.col("prev_month_quote_volume").rank("ordinal", descending=True)
                        .over("month").cast(pl.Int32).alias("rank"))
          .select("month", "symbol", "rank", "prev_month_quote_volume"))
    for n in top_ns:
        um = um.with_columns((pl.col("rank") <= n).alias(f"in_top{n}"))
    return _write(um.sort("month", "rank"), "universe_monthly")


def current_top(n: int = 50) -> list[str]:
    um = pl.read_parquet(_meta_path("universe_monthly"))
    this_month = date.today().strftime("%Y-%m")
    latest = um.filter(pl.col("month") <= this_month)["month"].max()
    return um.filter((pl.col("month") == latest) & (pl.col("rank") <= n)).sort("rank")["symbol"].to_list()


if __name__ == "__main__":
    s = build_symbols()
    print(f"symbols: {s.height}, delisted: {s['delisted'].sum()}, has_spot: {s['has_spot'].sum()}")
    um = build_monthly()
    print(um.filter(pl.col("month") == "2024-01").head(10))
    print("current top10:", current_top(10))
