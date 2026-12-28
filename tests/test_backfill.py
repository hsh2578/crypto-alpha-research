import polars as pl
import pytest

from collectors import archive, backfill
from collectors.backfill import plan, run
from collectors.common import write_partition

K = "data/futures/um/monthly/klines/BTCUSDT/1d/BTCUSDT-1d-{}.zip"
M = "data/futures/um/daily/metrics/BTCUSDT/BTCUSDT-metrics-{}.zip"


@pytest.fixture
def fake_archive(monkeypatch, fixture_zip):
    """archive 의 네트워크 함수를 가짜로 바꾼다. files 는 키 목록, missing=True 면 download 가 404."""

    def _install(files: list[str], missing: bool = False):
        monkeypatch.setattr(archive, "list_files", lambda *a, **k: list(files))
        monkeypatch.setattr(archive, "list_symbols", lambda *a, **k: ["BTCUSDT"])

        def _download(key):
            if missing:
                raise FileNotFoundError(key)
            return fixture_zip("um_klines_header.csv")

        monkeypatch.setattr(archive, "download", _download)

    return _install


def test_plan_excludes_existing_and_since(tmp_data_dir, fake_archive):
    fake_archive([K.format("2022-12"), K.format("2023-01"), K.format("2023-02")])
    write_partition(pl.DataFrame({"ts": [1]}), "um_klines_1d",
                    {"symbol": "BTCUSDT", "year": "2023", "month": "01"})
    keys = plan("um_klines_1d", ["BTCUSDT"], since="2023-01")
    assert [k[-11:-4] for k in keys] == ["2023-02"]


def test_backfill_skips_existing(tmp_data_dir, fake_archive):
    fake_archive([K.format("2024-01")])
    assert run("um_klines_1d", ["BTCUSDT"])["ok"] == 1
    assert run("um_klines_1d", ["BTCUSDT"])["skipped"] == 1
    p = tmp_data_dir / "raw/um_klines_1d/symbol=BTCUSDT/year=2024/month=01.parquet"
    assert pl.read_parquet(p).height == 2  # 픽스처 행 수 그대로, 중복 없음


def test_404_logged_as_gap(tmp_data_dir, fake_archive):
    fake_archive([M.format("2021-06-01")], missing=True)
    assert run("um_metrics", ["BTCUSDT"])["failed"] == 1
    gaps = pl.read_parquet(next((tmp_data_dir / "meta/gaps").rglob("*.parquet")))
    assert gaps["reason"][0] == "archive_missing" and gaps["symbol"][0] == "BTCUSDT"


def test_plan_skips_unparsable_key(tmp_data_dir, fake_archive):
    fake_archive([M.format("2024-01-02"), "data/futures/um/daily/metrics/MATICUSDT/MATICUSDT-metrics-1993.zip"])
    assert plan("um_metrics", ["BTCUSDT"], None) == [M.format("2024-01-02")]  # 날짜 없는 이상 파일은 건너뜀


def test_aggtrades_requires_symbols(tmp_data_dir, fake_archive):
    fake_archive([])
    with pytest.raises(ValueError):
        run("um_aggtrades", None)


def test_aggtrades_routes_to_1s(tmp_data_dir, monkeypatch, fixture_zip):
    A = "data/futures/um/daily/aggTrades/BTCUSDT/BTCUSDT-aggTrades-2024-01-02.zip"
    monkeypatch.setattr(archive, "list_files", lambda *a, **k: [A])
    monkeypatch.setattr(archive, "download", lambda key: fixture_zip("aggtrades.csv"))
    assert run("um_aggtrades", ["BTCUSDT"])["ok"] == 1
    assert (tmp_data_dir / "raw/um_aggtrades_1s/symbol=BTCUSDT/date=2024-01-02.parquet").exists()
    assert not (tmp_data_dir / "raw/um_aggtrades/symbol=BTCUSDT/date=2024-01-02.parquet").exists()
    assert run("um_aggtrades", ["BTCUSDT"])["skipped"] == 1  # 1s 파티션 기준으로 건너뜀


def test_plan_refetches_partial_partition(tmp_data_dir, fake_archive):
    from collectors.recent import merge_into_month
    fake_archive([K.format("2026-11")])
    part = {"symbol": "BTCUSDT", "year": "2026", "month": "11"}
    merge_into_month("um_klines_1d", part, pl.DataFrame({"ts": [1]}))   # daily 폴더로 만든 임시 월 파티션
    assert plan("um_klines_1d", ["BTCUSDT"], None) == [K.format("2026-11")]  # 공식 monthly 가 나오면 다시 받는다
    assert run("um_klines_1d", ["BTCUSDT"])["ok"] == 1
    assert plan("um_klines_1d", ["BTCUSDT"], None) == []                 # 받은 뒤엔 확정 → 건너뜀
    assert pl.read_parquet(tmp_data_dir / "raw/um_klines_1d/symbol=BTCUSDT/year=2026/month=11.parquet").height == 2


def test_force_replans_existing(tmp_data_dir, fake_archive):
    fake_archive([K.format("2024-01")])
    run("um_klines_1d", ["BTCUSDT"])
    assert plan("um_klines_1d", ["BTCUSDT"], None, force=True) == [K.format("2024-01")]
