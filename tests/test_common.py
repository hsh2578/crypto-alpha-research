import polars as pl

from collectors.common import exclusive_lock, flush_meta, log_run, partition_exists, write_partition


def test_write_partition_overwrites(tmp_data_dir):
    df = pl.DataFrame({"ts": [1, 2], "v": [1.0, 2.0]})
    part = {"symbol": "BTCUSDT", "year": "2024", "month": "01"}
    p = write_partition(df, "um_klines_1d", part)
    write_partition(df, "um_klines_1d", part)
    assert p == tmp_data_dir / "raw/um_klines_1d/symbol=BTCUSDT/year=2024/month=01.parquet"
    assert pl.read_parquet(p).height == 2  # 덮어쓰기, 중복 없음
    assert partition_exists("um_klines_1d", part)
    assert not partition_exists("um_klines_1d", {**part, "month": "02"})


def test_log_run_appends(tmp_data_dir):
    log_run("um_klines_1d", "BTCUSDT/2024-01", 10, "ok", 1.2)
    log_run("um_klines_1d", "ETHUSDT/2024-01", 11, "ok", 1.0)
    flush_meta()
    files = list((tmp_data_dir / "meta/collector_runs").rglob("*.parquet"))
    assert sum(pl.read_parquet(f).height for f in files) == 2


def test_log_run_threadsafe(tmp_data_dir):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(lambda i: log_run("x", str(i), i, "ok", 0.0), range(64)))
    flush_meta()
    files = list((tmp_data_dir / "meta/collector_runs").rglob("*.parquet"))
    assert sum(pl.read_parquet(f).height for f in files) == 64


def test_exclusive_lock_ignores_file_left_by_dead_process(tmp_data_dir):
    """Ctrl+C·로그오프로 죽은 프로세스는 락 파일을 지우지 못한다(11/17 큐 6단계 연속 exit=1). OS 락은 프로세스와 함께 풀린다."""
    (tmp_data_dir / ".backfill.lock").write_text("99999")  # 파일만 있고 OS 락은 없음
    with exclusive_lock("backfill") as got:
        assert got is True


def test_exclusive_lock_blocks_second_holder(tmp_data_dir):
    with exclusive_lock("backfill") as got:
        assert got is True
        with exclusive_lock("backfill") as again:
            assert again is False
    with exclusive_lock("backfill") as after:
        assert after is True  # 해제 후 다시 잡힘
