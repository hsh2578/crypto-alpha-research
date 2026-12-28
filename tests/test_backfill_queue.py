import sys
from pathlib import Path

import polars as pl

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import backfill_queue  # noqa: E402


def test_universe_symbols_are_top50_members_unique_sorted(tmp_data_dir):
    """1분봉은 전 종목(1,080, 25~35GB)이 아니라 월별 상위 50 에 들었던 종목만 받는다(11/17 사용자 결정)."""
    (tmp_data_dir / "meta").mkdir()
    pl.DataFrame({
        "month": ["2024-01", "2024-01", "2024-02", "2024-02"],
        "symbol": ["ETHUSDT", "BTCUSDT", "BTCUSDT", "DOGEUSDT"],
        "in_top50": [True, True, True, False],
    }).write_parquet(tmp_data_dir / "meta/universe_monthly.parquet")
    assert backfill_queue.universe_symbols() == "BTCUSDT,ETHUSDT"
