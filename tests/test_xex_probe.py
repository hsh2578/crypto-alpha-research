import numpy as np
import polars as pl

from research import xex_probe as xp


def _s(px, sell, mq, mh, off=0.0, dev=None):
    n = len(px)
    return pl.DataFrame({"ts": np.arange(n) * 2000, "px": px, "sell": sell, "m_q": mq, "m_h": mh,
                         "off": [off] * n, "dev": dev if dev is not None else [0.0] * n})


def test_xemm_fill_and_pnl():
    # 기준 100, θ=10bp → 매수호가 99.90. 매도주도 체결 99.80 이 관통 → 체결, 헤지 100(반쪽 스프레드 0)
    s = _s([99.80, 100.0], [True, True], [100.0, 100.0], [100.0, 100.0])
    r = xp.xemm(s, 10, False, 0.0, 2.0, 5.5)
    assert r["n"] == 1
    assert abs(r["bp"] - ((100 / 99.9 - 1) * 1e4 - 2.0 - xp.HUB_T)) < 1e-9


def test_xemm_no_fill_at_touch_when_through():
    s = _s([99.90], [True], [100.0], [100.0])
    assert xp.xemm(s, 10, False, 0.0, 2.0)["n"] == 0


def test_taker_round_trip_counts_costs():
    # 괴리 +40bp(매도주도) 진입 → 다음 매수주도 체결에서 괴리 0 으로 청산: 손익 = 40 − 2×(5.5+5) − 0
    s = _s([1, 1], [True, False], [1, 1], [1, 1], dev=[40.0, 0.0]).with_columns(pl.lit(0).alias("age"))
    r = xp.taker(s, 0.0, 5.5)
    assert r["n"] == 1 and abs(r["bp"] - (40 - 21)) < 1e-9


def test_taker_latency_uses_later_fill():
    # t=0 괴리 40(매도주도) 결정 → 200ms 뒤 첫 매도주도 체결(t=2000, 괴리 25)에 진입 → t=4000 매수주도 괴리 0 청산
    s = _s([1, 1, 1], [True, True, False], [1] * 3, [1] * 3, dev=[40.0, 25.0, 0.0]).with_columns(pl.lit(0).alias("age"))
    r = xp.taker(s, 0.0, 5.5, lat=200)
    assert r["n"] == 1 and abs(r["bp"] - (25 - 21)) < 1e-9
