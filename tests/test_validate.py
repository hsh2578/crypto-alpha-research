import polars as pl

from collectors import daily_job
from collectors.validate import check


def _k(ts):
    n = len(ts)
    return pl.DataFrame({"ts": ts, "open": [1.0] * n, "high": [1.0] * n, "low": [1.0] * n, "close": [1.0] * n,
                         "volume": [1.0] * n, "close_ts": [t + 1 for t in ts], "quote_volume": [1.0] * n,
                         "trades": [1] * n, "taker_buy_volume": [0.0] * n, "taker_buy_quote_volume": [0.0] * n})


def test_validate_detects_missing_candle():
    msgs = check("um_klines_1h", _k([0, 3_600_000, 10_800_000]))  # 2시 캔들 빠짐
    assert any("missing" in m for m in msgs)


def test_validate_clean_candles():
    assert check("um_klines_1h", _k([0, 3_600_000, 7_200_000])) == []


def test_validate_detects_duplicate_and_unsorted():
    msgs = check("um_klines_1h", _k([3_600_000, 0, 0]))
    assert any("duplicate" in m for m in msgs) and any("monotonic" in m for m in msgs)


def test_validate_detects_negative_oi():
    df = pl.DataFrame({"ts": [0, 300_000], "oi": [1.0, -5.0], "oi_value": [1.0, 1.0], "top_ls_account": [1.0] * 2,
                       "top_ls_position": [1.0] * 2, "global_ls_account": [1.0] * 2, "taker_ls_vol": [1.0] * 2})
    assert any("negative" in m for m in check("um_metrics", df))


def test_daily_job_continues_after_failure(monkeypatch, tmp_data_dir):  # flush_meta 가 실데이터 meta 에 쓰지 않게
    calls = []

    def boom():
        calls.append("rest")
        raise RuntimeError("rest down")

    monkeypatch.setattr(daily_job, "STEPS", [("rest", boom), ("panel", lambda: calls.append("panel"))])
    sent = []
    monkeypatch.setattr(daily_job, "telegram", lambda t: sent.append(t))
    monkeypatch.setattr(daily_job, "disk_free_gb", lambda: 100.0)
    failed = daily_job.main()
    assert calls == ["rest", "panel"] and failed == ["rest"]
    assert sent and "rest" in sent[-1]


def test_validate_bookdepth_same_ts_many_pct_is_not_duplicate():
    df = pl.DataFrame({"ts": [0, 0, 0, 60_000], "pct": [-1.0, 1.0, 5.0, -1.0], "depth": [1.0] * 4, "notional": [1.0] * 4})
    assert check("um_bookdepth", df) == []
