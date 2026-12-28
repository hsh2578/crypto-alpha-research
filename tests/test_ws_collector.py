import json

import polars as pl

from collectors import ws_collector
from collectors.ws_collector import DailyWriter, day_of, parse_liquidation, parse_trade

FORCE_ORDER = {"e": "forceOrder", "E": 1704153600100,
               "o": {"s": "BTCUSDT", "S": "SELL", "o": "LIMIT", "f": "IOC", "q": "0.014", "p": "42000.1",
                     "ap": "42001.5", "X": "FILLED", "l": "0.014", "z": "0.014", "T": 1704153600050}}
AGG_TRADE = {"e": "trade", "s": "BTCUSDT", "p": "42000.5", "q": "0.5", "T": 1704153600200, "m": False, "X": "MARKET"}


def test_parse_liquidation():
    r = parse_liquidation(FORCE_ORDER)
    assert r == {"ts": 1704153600050, "symbol": "BTCUSDT", "side": "SELL", "price": 42001.5,
                 "qty": 0.014, "quote_qty": 42001.5 * 0.014, "order_status": "FILLED"}


def test_parse_trade_taker_side():
    r = parse_trade(AGG_TRADE)
    assert r["ts"] == 1704153600200 and r["symbol"] == "BTCUSDT"
    assert r["taker_buy"] is True and r["quote_qty"] == 42000.5 * 0.5


def test_day_of():
    assert day_of(1704153599000) == "2024-01-01" and day_of(1704153600000) == "2024-01-02"


def test_rotate_at_midnight(tmp_data_dir):
    w = DailyWriter("ws_liquidations", lambda r: {"date": day_of(r["ts"])})
    w.add({"ts": 1704153599000, "symbol": "BTCUSDT", "qty": 1.0})
    w.add({"ts": 1704153600000, "symbol": "BTCUSDT", "qty": 2.0})
    w.close()
    p1 = tmp_data_dir / "raw/ws_liquidations/date=2024-01-01.parquet"
    p2 = tmp_data_dir / "raw/ws_liquidations/date=2024-01-02.parquet"
    assert p1.exists() and p2.exists()
    assert pl.read_parquet(p1).height == 1 and pl.read_parquet(p2)["qty"][0] == 2.0


def test_daily_writer_flush_rewrites_whole_day(tmp_data_dir):
    w = DailyWriter("ws_liquidations", lambda r: {"date": day_of(r["ts"])}, flush_rows=2)
    for i in range(5):
        w.add({"ts": 1704153600000 + i, "symbol": "BTCUSDT", "qty": float(i)})
    w.close()
    assert pl.read_parquet(tmp_data_dir / "raw/ws_liquidations/date=2024-01-02.parquet").height == 5


def test_gap_recorded_on_disconnect(tmp_data_dir, monkeypatch):
    gaps = []
    monkeypatch.setattr(ws_collector, "log_gap", lambda *a: gaps.append(a))
    tracker = ws_collector.GapTracker("ws_liquidations")
    tracker.disconnected(1000)
    tracker.disconnected(1500)  # 이미 끊긴 상태에서 다시 호출돼도 시작 시각 유지
    tracker.reconnected(5000)
    assert gaps == [("ws_liquidations", "*", 1000, 5000, "disconnected")]
    tracker.reconnected(6000)  # 끊긴 적 없으면 기록 없음
    assert len(gaps) == 1


def test_daily_writer_survives_restart(tmp_data_dir):
    w = DailyWriter("ws_liquidations", lambda r: {"date": day_of(r["ts"])})
    w.add({"ts": 1704153600000, "symbol": "BTCUSDT", "qty": 1.0})
    w.close()
    w2 = DailyWriter("ws_liquidations", lambda r: {"date": day_of(r["ts"])})  # 프로세스 재시작
    w2.add({"ts": 1704153601000, "symbol": "BTCUSDT", "qty": 2.0})
    w2.close()
    assert pl.read_parquet(tmp_data_dir / "raw/ws_liquidations/date=2024-01-02.parquet").height == 2


def test_add_flush_error_does_not_raise(tmp_data_dir, monkeypatch):
    monkeypatch.setattr(ws_collector, "write_partition", lambda *a, **k: (_ for _ in ()).throw(PermissionError("locked")))
    w = DailyWriter("ws_liquidations", lambda r: {"date": day_of(r["ts"])}, flush_rows=1)
    w.add({"ts": 1704153600000, "symbol": "BTCUSDT", "qty": 1.0})  # 파일 잠김 → 예외가 밖으로 나오면 안 됨
    assert len(w._buf) == 1


def test_hourly_partition_rotates_and_drops_stale(tmp_data_dir):
    w = DailyWriter("ws_orderbook_raw_1s", lambda r: {"symbol": r["symbol"], "date": day_of(r["ts"]),
                                                      "hour": ws_collector.hour_of(r["ts"])})
    w.add({"ts": 1704153600000, "symbol": "BTCUSDT", "bp1": 1.0})
    w.add({"ts": 1704157200000, "symbol": "BTCUSDT", "bp1": 2.0})  # 다음 시간
    w.flush()
    assert (tmp_data_dir / "raw/ws_orderbook_raw_1s/symbol=BTCUSDT/date=2024-01-02/hour=00.parquet").exists()
    assert (tmp_data_dir / "raw/ws_orderbook_raw_1s/symbol=BTCUSDT/date=2024-01-02/hour=01.parquet").exists()
    assert len(w._buf) == 0  # 과거 시간·날짜 버퍼는 메모리에서 비움


def test_refresh_symbols_logs_unsubscribed(tmp_data_dir, monkeypatch):
    gaps = []
    monkeypatch.setattr(ws_collector, "log_gap", lambda *a: gaps.append(a))
    c = ws_collector.Collector(["BTCUSDT", "ETHUSDT", "XRPUSDT"])
    removed = c.refresh_symbols(["BTCUSDT", "ETHUSDT", "SOLUSDT"])
    assert removed == ["XRPUSDT"] and c.symbols == ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
    assert gaps and gaps[0][0] == "ws_orderbook_1m" and gaps[0][1] == "XRPUSDT" and gaps[0][4] == "unsubscribed"


def test_startup_gap_recorded(tmp_data_dir, monkeypatch):
    gaps = []
    monkeypatch.setattr(ws_collector, "log_gap", lambda *a: gaps.append(a))
    now = ws_collector.now_ms()
    last = now - 10 * 60_000
    pl.DataFrame({"ts": [last], "symbol": ["BTCUSDT"], "volume": [1.0]}).pipe(
        lambda df: ws_collector.write_partition(df, "ws_trades_1m", {"date": day_of(last), "symbol": "BTCUSDT"}))
    ws_collector.record_startup_gap(now)
    assert gaps == [("ws_collector", "*", last, now, "disconnected")]
