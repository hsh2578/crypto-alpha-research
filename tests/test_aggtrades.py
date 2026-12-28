from datetime import date, timedelta

import polars as pl
import pytest

from collectors import aggtrades
from collectors.aggtrades import process, prune_raw, to_1s
from collectors.common import write_partition


def _ticks():
    return pl.DataFrame({
        "agg_id": [1, 2, 3], "price": [1.0, 2.0, 3.0], "qty": [1.0, 1.0, 2.0],
        "first_id": [1, 2, 3], "last_id": [1, 2, 3], "ts": [1000, 1500, 3200],
        "is_buyer_maker": [True, False, True],
    })


def test_to_1s_no_zero_fill():
    s = to_1s(_ticks())
    assert s.columns == ["ts", "open", "high", "low", "close", "volume", "quote_volume",
                         "taker_buy_volume", "taker_sell_volume", "trades"]
    assert s["ts"].to_list() == [1000, 3000]  # 2초대는 체결 없음 → 행 없음
    assert s["open"][0] == 1.0 and s["close"][0] == 2.0 and s["high"][0] == 2.0
    assert s["taker_buy_volume"][0] == 1.0 and s["taker_sell_volume"][0] == 1.0  # m=True → 테이커 매도
    assert s["quote_volume"][1] == 6.0 and s["trades"][0] == 2


def test_process_keeps_raw_only_recent(tmp_data_dir, monkeypatch, fixture_zip):
    monkeypatch.setattr(aggtrades.archive, "download", lambda key: fixture_zip("aggtrades.csv"))
    old = (date.today() - timedelta(days=200)).isoformat()
    new = (date.today() - timedelta(days=10)).isoformat()
    process("BTCUSDT", old)
    process("BTCUSDT", new)
    assert (tmp_data_dir / f"raw/um_aggtrades_1s/symbol=BTCUSDT/date={old}.parquet").exists()
    assert not (tmp_data_dir / f"raw/um_aggtrades_raw/symbol=BTCUSDT/date={old}.parquet").exists()
    assert (tmp_data_dir / f"raw/um_aggtrades_raw/symbol=BTCUSDT/date={new}.parquet").exists()


def test_prune_raw_keeps_90_days(tmp_data_dir):
    for d in (100, 91, 89, 1):
        ds = (date.today() - timedelta(days=d)).isoformat()
        write_partition(pl.DataFrame({"ts": [1]}), "um_aggtrades_raw", {"symbol": "BTCUSDT", "date": ds})
    assert prune_raw(keep_days=90) == 2
    left = sorted(p.name for p in (tmp_data_dir / "raw/um_aggtrades_raw/symbol=BTCUSDT").glob("*.parquet"))
    assert len(left) == 2 and all(f"date={(date.today() - timedelta(days=d)).isoformat()}" in n
                                  for n, d in zip(left, (89, 1)))
