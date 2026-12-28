import polars as pl
import pytest

from collectors import coingecko
from collectors.coingecko import backfill_mcap, build_mapping_from

MARKETS = [
    {"id": "bitcoin", "symbol": "btc", "market_cap": 1.3e12},
    {"id": "pepe", "symbol": "pepe", "market_cap": 4e9},
    {"id": "pepe-fake", "symbol": "pepe", "market_cap": 1e6},  # 같은 심볼, 시총 작음 → 탈락
]
CHART = {"prices": [[1794700800000, 64120.2], [1794787200000, 65305.3], [1794873600000, 64840.9],
                    [1794906040000, 64227.9]],  # 마지막은 당일 진행 중 값 → 제거
         "market_caps": [[1794700800000, 1.289e12], [1794787200000, 1.313e12], [1794873600000, 1.304e12],
                         [1794906040000, 1.292e12]],
         "total_volumes": [[1794700800000, 3e10], [1794787200000, 3.1e10], [1794873600000, 2.9e10],
                           [1794906040000, 1e10]]}


def test_mapping_strips_1000_prefix():
    m = build_mapping_from(MARKETS, bases=["BTC", "1000PEPE", "ZZZ", "1000000MOG"])
    row = {r["base"]: r for r in m.iter_rows(named=True)}
    assert row["BTC"]["coingecko_id"] == "bitcoin" and row["BTC"]["multiplier"] == 1
    assert row["1000PEPE"]["coingecko_id"] == "pepe" and row["1000PEPE"]["multiplier"] == 1000
    assert row["ZZZ"]["coingecko_id"] is None
    assert row["1000000MOG"]["coingecko_id"] is None and row["1000000MOG"]["multiplier"] == 1_000_000


def test_mcap_schema(monkeypatch):
    monkeypatch.setattr(coingecko, "_get", lambda path, params=None: CHART)
    df = backfill_mcap("bitcoin", days="max")
    assert df.columns == ["ts", "mcap_usd", "volume_usd", "price_usd"]
    assert df["ts"].dtype == pl.Int64
    assert df.height == 3 and df["ts"][-1] == 1794873600000  # 당일 진행 중 행 제거
    assert df["mcap_usd"][0] == pytest.approx(1.289e12)
