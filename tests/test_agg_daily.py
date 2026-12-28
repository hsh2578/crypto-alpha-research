"""collectors/agg_daily.py — 심볼/일 파티션(150만 파일)인 metrics·bookdepth 를 심볼별로 일 집계해 panel/agg/ 에 증분 저장.
panel.build_daily 는 이 집계가 있으면 raw 대신 그걸 조인한다 (11/18 패널 재생성이 메모리 부족으로 두 번 죽은 뒤)."""
from datetime import date

import polars as pl
import pytest

from collectors import agg_daily
from collectors.common import write_partition
from collectors.panel import build_daily

DAY = 86_400_000
D0 = 1704067200000


def _metrics(day_ms: int, last_oi: float) -> pl.DataFrame:
    return pl.DataFrame({"ts": [day_ms, day_ms + 300_000, day_ms + DAY - 300_000], "oi": [1.0, 2.0, last_oi],
                         "oi_value": [10.0, 20.0, 30.0], "top_ls_account": [1.5] * 3, "top_ls_position": [1.2] * 3,
                         "global_ls_account": [1.6, 1.6, None], "taker_ls_vol": [0.4, 0.6, 0.5]})


def _bd(day_ms: int) -> pl.DataFrame:
    return pl.DataFrame({"ts": [day_ms] * 4 + [day_ms + 3_600_000] * 4, "pct": [-5.0, -1.0, 1.0, 5.0] * 2,
                         "depth": [500.0, 300.0, 100.0, 200.0] * 2, "notional": [1.0] * 8})


def test_metrics_daily_incremental_and_last_non_null(tmp_data_dir):
    write_partition(_metrics(D0, 100.0), "um_metrics", {"symbol": "BTCUSDT", "date": "2024-01-01"})
    write_partition(_metrics(D0 + DAY, 110.0), "um_metrics", {"symbol": "BTCUSDT", "date": "2024-01-02"})
    out = pl.read_parquet(agg_daily.build("um_metrics"))
    assert out.height == 2 and out.columns[:2] == ["date", "symbol"]
    r = out.filter(pl.col("date") == date(2024, 1, 2)).row(0, named=True)
    assert r["oi_close"] == 110.0 and r["taker_ls_vol_mean"] == pytest.approx(0.5)
    assert r["global_ls_account_close"] == pytest.approx(1.6)   # 마지막 행 null → 마지막 비null (preprocessing.md §3)
    # 증분: 새 날짜 파일만 읽어 붙인다
    write_partition(_metrics(D0 + 2 * DAY, 120.0), "um_metrics", {"symbol": "BTCUSDT", "date": "2024-01-03"})
    out2 = pl.read_parquet(agg_daily.build("um_metrics"))
    assert out2.height == 3 and out2.filter(pl.col("date") == date(2024, 1, 3))["oi_close"][0] == 120.0
    assert out2.select("date", "symbol").is_unique().all()


def test_bookdepth_daily_and_panel_uses_agg(tmp_data_dir):
    k1d = pl.DataFrame({"ts": [D0], "open": [100.0], "high": [110.0], "low": [90.0], "close": [105.0], "volume": [10.0],
                        "close_ts": [D0 + DAY - 1], "quote_volume": [1000.0], "trades": [50], "taker_buy_volume": [6.0],
                        "taker_buy_quote_volume": [600.0]})
    write_partition(k1d, "um_klines_1d", {"symbol": "BTCUSDT", "year": "2024", "month": "01"})
    write_partition(_bd(D0), "um_bookdepth", {"symbol": "BTCUSDT", "date": "2024-01-01"})
    write_partition(_metrics(D0, 100.0), "um_metrics", {"symbol": "BTCUSDT", "date": "2024-01-01"})
    bd = pl.read_parquet(agg_daily.build("um_bookdepth"))
    assert bd["bd_imb_1pct_mean"][0] == pytest.approx((300 - 100) / 400)
    agg_daily.build("um_metrics")
    # raw 를 지워도 패널이 집계 파일로 채워진다
    import shutil
    shutil.rmtree(tmp_data_dir / "raw" / "um_metrics"); shutil.rmtree(tmp_data_dir / "raw" / "um_bookdepth")
    p = pl.read_parquet(build_daily())
    assert p["oi_close"][0] == 100.0 and p["bd_imb_5pct_mean"][0] == pytest.approx((500 - 200) / 700)
