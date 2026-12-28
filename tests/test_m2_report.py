"""research/m2_report.py — 패널 구버전 거부, 합성 패널에서 보고서 전체 절 렌더."""
import math
import random
from datetime import date, timedelta

import polars as pl
import pytest

from factors import _xs
from research import m2_report

D0 = date(2021, 1, 1)


def _panel(n_syms: int = 20, n_days: int = 400, seed: int = 0, funding: float | None = 0.0) -> pl.DataFrame:
    rng = random.Random(seed)
    rows = []
    for k in range(n_syms):
        c = 100.0 * (1 + k)
        for i in range(n_days):
            o = c
            c = c * math.exp(rng.gauss(0, 0.04))
            rows.append({"date": D0 + timedelta(i), "symbol": f"S{k:02d}USDT", "open": o,
                         "high": max(o, c) * 1.01, "low": min(o, c) * 0.99, "close": c,
                         "quote_volume": 1e6 * (1 + k), "mcap_usd": 1e8 * (1 + k) * (1 + rng.random()),
                         "mcap_source": "proxy" if i < 200 else "coingecko",
                         "in_top50": True, "in_top100": True, "listed": True, "funding_sum": funding})
    return pl.DataFrame(rows)


def _cfg() -> dict:
    cfg = _xs.load_cfg()
    return {**cfg, "start": "2021-01-01", "price_start": "2021-01-01", "select_end": "2021-08-31",
            "valid_start": "2021-09-01", "top": 3, "bottom": 3, "min_leg": 2, "min_ic_n": 5,
            "periods": {"앞": ["2021-01-01", "2021-08-31"], "뒤": ["2021-09-01", "2022-12-31"]}}


def test_report_refuses_stale_panel():
    with pytest.raises(RuntimeError, match="stale"):
        m2_report.check_fresh(_panel(n_syms=3, n_days=5, funding=None))


def test_report_renders_sections_on_synthetic_panel(tmp_path):
    res = m2_report.run(_cfg(), _panel())
    md = m2_report.render(res)
    for sec in ("## 1. 데이터", "## 2. 팩터별 IC", "## 3. 5분위", "## 4. 팩터 상관", "## 5. 합성 롱숏", "## 8. 전제"):
        assert sec in md, sec
    assert set(res["scores"].columns) >= {"date", "symbol", "score"}
    assert res["ic"].filter(pl.col("factor") == "ret_4w").height > 0
