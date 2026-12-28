import json

import polars as pl
import pytest

from collectors import rest
from collectors.rest import daily, fetch_ls, fetch_oi, fetch_premium_index

LS_JSON = [{"symbol": "BTCUSDT", "longAccount": "0.7531", "longShortRatio": "3.0502",
            "shortAccount": "0.2469", "timestamp": 1794787200000},
           {"symbol": "BTCUSDT", "longAccount": "0.7241", "longShortRatio": "2.6245",
            "shortAccount": "0.2759", "timestamp": 1794873600000}]
OI_JSON = [{"symbol": "BTCUSDT", "sumOpenInterest": "80000.5", "sumOpenInterestValue": "6.0e9",
            "timestamp": 1794787200000}]
PREMIUM_JSON = [{"symbol": "BTCUSDT", "markPrice": "75000.1", "indexPrice": "74990.0",
                 "lastFundingRate": "0.0001", "nextFundingTime": 1794902400000, "time": 1794880000000},
                {"symbol": "ETHUSDT", "markPrice": "2500.0", "indexPrice": "2499.0",
                 "lastFundingRate": "-0.0002", "nextFundingTime": 1794902400000, "time": 1794880000000}]


class _Resp:
    def __init__(self, payload, status=200):
        self._p, self.status_code = payload, status

    def json(self):
        return self._p

    def raise_for_status(self):
        pass


@pytest.fixture
def fake_get(monkeypatch):
    calls = []

    def _get(url, params=None, timeout=30):
        calls.append((url, params))
        if "LongShort" in url:
            return _Resp(LS_JSON)
        if "openInterestHist" in url:
            return _Resp(OI_JSON)
        if "premiumIndex" in url:
            return _Resp(PREMIUM_JSON)
        if "exchangeInfo" in url:
            return _Resp({"symbols": [{"symbol": "BTCUSDT", "status": "TRADING"}]})
        raise AssertionError(url)

    monkeypatch.setattr(rest.requests, "get", _get)
    monkeypatch.setattr(rest.time, "sleep", lambda s: None)
    return calls


def test_fetch_ls_schema(fake_get):
    df = fetch_ls("BTCUSDT", "global_account", period="1d")
    assert df.columns == ["ts", "symbol", "long_ratio", "short_ratio", "ls_ratio"]
    assert df["ts"][0] == 1794787200000 and df["ls_ratio"][1] == pytest.approx(2.6245)
    assert df["ts"].dtype == pl.Int64


def test_fetch_oi_schema(fake_get):
    df = fetch_oi("BTCUSDT")
    assert df.columns == ["ts", "symbol", "oi", "oi_value"] and df["oi"][0] == pytest.approx(80000.5)


def test_fetch_premium_schema(fake_get):
    df = fetch_premium_index()
    assert df.columns == ["ts", "symbol", "mark_price", "index_price", "last_funding_rate", "next_funding_ts"]
    assert df.height == 2 and df["last_funding_rate"][1] == pytest.approx(-0.0002)


def test_daily_writes_partitions(tmp_data_dir, fake_get, monkeypatch):
    monkeypatch.setattr(rest, "active_symbols", lambda: ["BTCUSDT"])
    daily(date="2026-11-17")
    assert (tmp_data_dir / "raw/rest_oi/date=2026-11-17/symbol=BTCUSDT.parquet").exists()
    for kind in ("global_account", "top_account", "top_position"):
        assert (tmp_data_dir / f"raw/rest_ls_{kind}/date=2026-11-17/symbol=BTCUSDT.parquet").exists()
    assert (tmp_data_dir / "raw/rest_premium/date=2026-11-17.parquet").exists()
    info = json.loads((tmp_data_dir / "raw/rest_exchangeinfo/date=2026-11-17.json").read_text())
    assert info["symbols"][0]["symbol"] == "BTCUSDT"
