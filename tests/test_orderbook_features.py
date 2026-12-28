import pytest

from collectors.orderbook_features import MinuteAgg, features


def _book():
    bids = [(100.0, 2.0)] + [(99.0 - i, 1.0) for i in range(19)]
    asks = [(101.0, 1.0)] + [(102.0 + i, 1.0) for i in range(19)]
    return bids, asks


def test_obi_and_wap():
    f = features(*_book())
    assert f["mid"] == 100.5
    assert f["spread_bps"] == pytest.approx(1 / 100.5 * 1e4)
    assert f["obi1"] == pytest.approx((2 - 1) / 3)
    assert f["wap1"] == pytest.approx((100 * 1 + 101 * 2) / 3)
    assert f["obi5"] == pytest.approx((6 - 5) / 11)
    assert f["obi20"] == pytest.approx((21 - 20) / 41)
    assert f["bid_depth5"] == 6 and f["ask_depth20"] == 20


def test_minute_agg_mean_and_last():
    agg = MinuteAgg()
    agg.add(60_000, {"obi1": 0.2, "mid": 100.0})
    agg.add(60_500, {"obi1": 0.6, "mid": 102.0})
    out = agg.flush(60_000)
    assert out["ts"] == 60_000 and out["n_updates"] == 2
    assert out["obi1_mean"] == pytest.approx(0.4) and out["obi1_last"] == 0.6
    assert out["mid_last"] == 102.0
    assert agg.flush(120_000) is None  # 비어 있으면 None (0 채우기 금지)
