from datetime import date

import polars as pl
import pytest

from collectors.common import write_partition
from collectors.panel import build_daily, build_hourly

DAY = 86_400_000
H = 3_600_000
D0 = 1704067200000  # 2024-01-01 00:00 UTC


class _Seed:
    """BTCUSDT 2024-01-01~03 raw 데이터. metrics 마지막 OI 는 날짜별로 다르게 심는다."""

    def __init__(self):
        self.last_oi = {"2024-01-01": 100.0, "2024-01-02": 110.0, "2024-01-03": 120.0}

    def metrics_last_oi(self, d: str) -> float:
        return self.last_oi[d]


@pytest.fixture
def seed_raw(tmp_data_dir):
    s = _Seed()
    days = [D0 + i * DAY for i in range(3)]
    k1d = pl.DataFrame({"ts": days, "open": [100.0] * 3, "high": [110.0] * 3, "low": [90.0] * 3,
                        "close": [105.0, 106.0, 107.0], "volume": [10.0] * 3, "close_ts": [d + DAY - 1 for d in days],
                        "quote_volume": [1000.0] * 3, "trades": [50] * 3, "taker_buy_volume": [6.0] * 3,
                        "taker_buy_quote_volume": [600.0] * 3})
    write_partition(k1d, "um_klines_1d", {"symbol": "BTCUSDT", "year": "2024", "month": "01"})
    k1h = pl.DataFrame({"ts": [D0 + i * H for i in range(72)], "open": [100.0] * 72, "high": [101.0] * 72,
                        "low": [99.0] * 72, "close": [100.5] * 72, "volume": [1.0] * 72,
                        "close_ts": [D0 + (i + 1) * H - 1 for i in range(72)], "quote_volume": [100.0] * 72,
                        "trades": [5] * 72, "taker_buy_volume": [0.5] * 72, "taker_buy_quote_volume": [50.0] * 72})
    write_partition(k1h, "um_klines_1h", {"symbol": "BTCUSDT", "year": "2024", "month": "01"})
    fund = pl.DataFrame({"ts": [d + h * H for d in days for h in (0, 8, 16)],
                         "interval_hours": [8] * 9, "funding_rate": [0.0001] * 9})
    write_partition(fund, "um_funding", {"symbol": "BTCUSDT", "year": "2024", "month": "01"})
    for i, d in enumerate(days):
        ds = date.fromtimestamp(d / 1000).isoformat()
        m = pl.DataFrame({"ts": [d, d + 5 * 60_000, d + DAY - 5 * 60_000], "oi": [1.0, 2.0, s.last_oi[ds]],
                          "oi_value": [10.0, 20.0, 30.0], "top_ls_account": [1.5] * 3, "top_ls_position": [1.2] * 3,
                          "global_ls_account": [1.6, 1.6, 1.8], "taker_ls_vol": [0.4, 0.6, 0.5]})
        write_partition(m, "um_metrics", {"symbol": "BTCUSDT", "date": ds})
        bd = pl.DataFrame({"ts": [d] * 4 + [d + 60_000] * 4, "pct": [-5.0, -1.0, 1.0, 5.0] * 2,
                           "depth": [500.0, 300.0, 100.0, 200.0] * 2, "notional": [1.0] * 8})
        write_partition(bd, "um_bookdepth", {"symbol": "BTCUSDT", "date": ds})
    return s


def test_daily_panel_funding_and_oi(seed_raw):
    p = pl.read_parquet(build_daily())
    r = p.filter((pl.col("symbol") == "BTCUSDT") & (pl.col("date") == date(2024, 1, 2)))
    assert r.height == 1
    assert r["funding_n"][0] == 3 and r["funding_sum"][0] == pytest.approx(0.0003)
    assert r["oi_close"][0] == seed_raw.metrics_last_oi("2024-01-02")
    assert r["global_ls_account_close"][0] == pytest.approx(1.8)
    assert r["taker_ls_vol_mean"][0] == pytest.approx(0.5)
    assert r["taker_buy_ratio"][0] == pytest.approx(0.6)
    assert r["bd_imb_1pct_mean"][0] == pytest.approx((300 - 100) / 400)
    assert r["bd_imb_5pct_mean"][0] == pytest.approx((500 - 200) / 700)
    assert r["mcap_source"][0] == "proxy"  # 매핑 없을 때
    assert r["mcap_usd"][0] == pytest.approx(106.0 * 110.0)


def test_daily_panel_no_zero_fill(seed_raw):
    p = pl.read_parquet(build_daily())
    assert p["liq_long_usd"].is_null().all()  # WS 데이터 없으면 null, 0 아님
    assert p["ob_obi5_mean"].is_null().all()
    assert p["spot_close"].is_null().all()


def test_hourly_funding_only_at_settlement(seed_raw):
    h = pl.read_parquet(build_hourly(2024))
    assert h.height == 72
    assert h.filter(pl.col("funding_rate").is_not_null()).height == 9  # 3일 × 3회
    assert h.filter(pl.col("ts") == D0 + 8 * H)["funding_rate"][0] == pytest.approx(0.0001)
    assert h.filter(pl.col("ts") == D0 + 9 * H)["funding_rate"][0] is None


def test_daily_panel_mcap_not_multiplied(seed_raw, tmp_data_dir):
    from collectors.common import write_partition
    meta = tmp_data_dir / "meta"; meta.mkdir(exist_ok=True)
    pl.DataFrame({"symbol": ["BTCUSDT"], "base": ["1000BTC"], "coingecko_id": ["bitcoin"],
                  "multiplier": [1000], "method": ["symbol"]}).write_parquet(meta / "coingecko_map.parquet")
    write_partition(pl.DataFrame({"ts": [D0 + DAY], "mcap_usd": [3e9], "volume_usd": [1.0], "price_usd": [1.0]}),
                    "cg_mcap", {"symbol": "BTCUSDT", "year": "2024"})
    p = pl.read_parquet(build_daily())
    r = p.filter(pl.col("date") == date(2024, 1, 2))
    assert r["mcap_source"][0] == "coingecko" and r["mcap_usd"][0] == pytest.approx(3e9)  # 시총에 1000배 금지
