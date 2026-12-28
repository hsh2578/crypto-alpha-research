"""11/18 사용자 "크립토 전략을 다양하게 적용할 것" → 선물 외 보조 출처 3개(키 불필요):
BTC 2011~/ETH 2016~ 장기 일봉(Bitstamp·Coinbase), Deribit 내재변동성 지수(DVOL), OKX 청산(바이낸스 forceOrder 가 이 네트워크에서 0건)."""
import polars as pl
import pytest

from collectors import deribit, history, okx_liquidations


def test_bitstamp_rows_to_ms_ascending():
    j = {"data": {"pair": "BTC/USD", "ohlc": [
        {"timestamp": "1313712000", "open": "10.9", "high": "11.0", "low": "10.5", "close": "10.8", "volume": "100.5"},
        {"timestamp": "1313625600", "open": "10.0", "high": "11.1", "low": "9.9", "close": "10.9", "volume": "80.0"}]}}
    df = history.bitstamp_frame(j)
    assert df.columns == ["ts", "open", "high", "low", "close", "volume"]
    assert df["ts"].to_list() == [1313625600000, 1313712000000]  # 초 → ms, 오름차순
    assert df["close"][1] == pytest.approx(10.8) and df["volume"].dtype == pl.Float64


def test_coinbase_rows_reorder_columns():
    # Coinbase 는 [time, low, high, open, close, volume] 내림차순
    raw = [[1463616000, 12.0, 15.0, 13.0, 14.0, 500.0], [1463529600, 11.0, 14.0, 12.5, 13.0, 400.0]]
    df = history.coinbase_frame(raw)
    assert df["ts"].to_list() == [1463529600000, 1463616000000]
    assert df.row(0, named=True) == {"ts": 1463529600000, "open": 12.5, "high": 14.0, "low": 11.0, "close": 13.0, "volume": 400.0}


def test_deribit_dvol_frame():
    res = {"data": [[1616630400000, 85.1, 90.2, 80.0, 88.3], [1616544000000, 84.0, 86.0, 82.0, 85.1]], "continuation": None}
    df = deribit.dvol_frame(res)
    assert df.columns == ["ts", "open", "high", "low", "close"]
    assert df["ts"].to_list() == [1616544000000, 1616630400000]


def test_okx_liquidation_parse_usdt_swap_only():
    msg = {"arg": {"channel": "liquidation-orders", "instType": "SWAP"},
           "data": [{"instId": "BTC-USDT-SWAP", "instType": "SWAP",
                     "details": [{"bkLoss": "0", "bkPx": "60000.5", "posSide": "long", "side": "sell", "sz": "3", "ts": "1700000000000"}]},
                    {"instId": "BTC-USD-SWAP", "instType": "SWAP",  # 코인마진은 제외
                     "details": [{"bkLoss": "0", "bkPx": "60000", "posSide": "short", "side": "buy", "sz": "1", "ts": "1700000000001"}]}]}
    rows = okx_liquidations.parse_msg(msg, ct_val={"BTC-USDT-SWAP": 0.01})
    assert rows == [{"ts": 1700000000000, "symbol": "BTCUSDT", "side": "SELL", "pos_side": "long",
                     "price": 60000.5, "qty": pytest.approx(0.03), "quote_qty": pytest.approx(1800.015)}]


def test_okx_parse_ignores_non_data_messages():
    assert okx_liquidations.parse_msg({"event": "subscribe", "arg": {}}, ct_val={}) == []
