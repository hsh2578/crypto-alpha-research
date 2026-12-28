import polars as pl

from collectors import recent
from collectors.common import write_partition
from collectors.recent import merge_into_month, supplement_klines


def test_merge_into_month_dedups_by_ts(tmp_data_dir):
    part = {"symbol": "BTCUSDT", "year": "2026", "month": "11"}
    write_partition(pl.DataFrame({"ts": [1, 2], "close": [1.0, 2.0]}), "um_klines_1d", part)
    merge_into_month("um_klines_1d", part, pl.DataFrame({"ts": [2, 3], "close": [2.5, 3.0]}))
    out = pl.read_parquet(tmp_data_dir / "raw/um_klines_1d/symbol=BTCUSDT/year=2026/month=11.parquet")
    assert out["ts"].to_list() == [1, 2, 3] and out["close"].to_list() == [1.0, 2.5, 3.0]  # 새 값이 이김


def test_supplement_klines_fetches_daily_files(tmp_data_dir, monkeypatch, fixture_zip):
    asked = []

    def _download(key):
        asked.append(key)
        if key.endswith("2026-11-17.zip"):
            raise FileNotFoundError(key)  # 오늘 파일은 아직 없음
        return fixture_zip("um_klines_header.csv")

    monkeypatch.setattr(recent.archive, "download", _download)
    n = supplement_klines("um_klines_1d", ["BTCUSDT"], days=["2026-11-15", "2026-11-16", "2026-11-17"])
    assert n == 2
    assert asked[0] == "data/futures/um/daily/klines/BTCUSDT/1d/BTCUSDT-1d-2026-11-15.zip"
    out = pl.read_parquet(tmp_data_dir / "raw/um_klines_1d/symbol=BTCUSDT/year=2026/month=11.parquet")
    assert out.height == 2  # 픽스처 2행이 두 번 와도 ts 기준 중복 제거


def test_supplement_skips_days_already_present(tmp_data_dir, monkeypatch):
    """이미 받은 날은 다시 받지 않는다(마지막 2일은 갱신). 매일 전 종목×월초부터 다 받으면 수만 요청이 된다."""
    asked = []
    monkeypatch.setattr(recent.archive, "download", lambda k: asked.append(k) or (_ for _ in ()).throw(FileNotFoundError(k)))
    day_ms = 86_400_000
    nov1 = 1793491200000  # 2026-11-01 UTC
    write_partition(pl.DataFrame({"ts": [nov1 + i * day_ms for i in range(10)], "close": [1.0] * 10}),
                    "um_klines_1d", {"symbol": "BTCUSDT", "year": "2026", "month": "11"})
    days = [f"2026-11-{d:02d}" for d in range(1, 13)]  # 1~12일 요청, 1~10일은 이미 있음
    supplement_klines("um_klines_1d", ["BTCUSDT"], days=days)
    got = sorted(k[-14:-4] for k in asked)
    assert got == ["2026-11-11", "2026-11-12"]  # 빠진 날 + 최근 2일만 (9·10일은 이미 있어 생략)


def test_supplement_spot_path(tmp_data_dir, monkeypatch, fixture_zip):
    asked = []
    monkeypatch.setattr(recent.archive, "download", lambda k: asked.append(k) or fixture_zip("spot_klines_noheader.csv"))
    supplement_klines("spot_klines_1d", ["BTCUSDT"], days=["2026-11-16"])
    assert asked == ["data/spot/daily/klines/BTCUSDT/1d/BTCUSDT-1d-2026-11-16.zip"]


def test_month_to_date_days_covers_from_first():
    from datetime import date
    from collectors.recent import month_to_date_days
    assert month_to_date_days(today=date(2026, 11, 18)) == [f"2026-11-{d:02d}" for d in range(1, 18)]
    assert month_to_date_days(today=date(2026, 11, 1)) == []   # 1일엔 어제가 지난달 → monthly 가 맡음
