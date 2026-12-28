import polars as pl
import pytest

from collectors.archive import download, list_symbols, parse, partition_for

KLINE_COLS = ["ts", "open", "high", "low", "close", "volume", "close_ts",
              "quote_volume", "trades", "taker_buy_volume", "taker_buy_quote_volume"]


def test_parse_klines_with_header(fixture_zip):
    df = parse("um_klines_1d", fixture_zip("um_klines_header.csv"))
    assert df.columns == KLINE_COLS
    assert df["ts"].dtype == pl.Int64 and df["ts"][0] == 1704067200000
    assert df["close"][1] == pytest.approx(44947.80)


def test_parse_klines_without_header(fixture_zip):
    df = parse("spot_klines_1d", fixture_zip("spot_klines_noheader.csv"))
    assert df.columns == KLINE_COLS
    assert df.height == 2 and df["ts"][0] == 1704067200000  # 첫 줄이 데이터로 읽혀야 함


def test_parse_funding_floors_ms_jitter(fixture_zip):
    df = parse("um_funding", fixture_zip("funding.csv"))
    assert df.columns == ["ts", "interval_hours", "funding_rate"]
    assert df["ts"].to_list() == [1704067200000, 1704096000000, 1704124800000]  # 실파일은 정시에서 몇 ms 어긋남
    assert df["funding_rate"][0] == pytest.approx(0.00037409) and df["interval_hours"][0] == 8


def test_parse_metrics_string_time_and_sorts(fixture_zip):
    df = parse("um_metrics", fixture_zip("metrics.csv"))  # 실파일은 행 순서가 뒤섞여 있음
    assert df.columns == ["ts", "oi", "oi_value", "top_ls_account", "top_ls_position",
                          "global_ls_account", "taker_ls_vol"]
    assert df["ts"].is_sorted() and df["ts"][0] == 1609459200000 and df["oi"][0] == pytest.approx(34935.881)
    assert df["ts"][1] - df["ts"][0] == 300_000
    # 실파일(1000BTTCUSDT 2022-01-28 등)은 L/S 비율이 따옴표 빈 문자열 "" 인 행이 있음 → null (파일 전체 실패 금지)
    assert df["top_ls_account"][2] is None and df["taker_ls_vol"][2] is None
    assert df["oi"][2] == pytest.approx(34945.0) and df["global_ls_account"][2] == pytest.approx(1.6)
    # 2020-09~2021-05 실파일은 모든 행이 정확히 두 번 들어 있음(BTC 75,255 중복) → ts 기준 하나만
    assert df.height == 5 and df["ts"].n_unique() == 5
    # OI=0 행이 481건(24일) 있음 — BTC 미결제약정이 0일 수는 없으니 결측(null). 0 으로 두면 OI 변화율이 ±100% 로 튄다
    assert df["oi"][3] is None and df["oi_value"][3] is None and df["global_ls_account"][3] == pytest.approx(1.6)  # 00:15 행


def test_parse_bookdepth_aggregates_hourly(fixture_zip):
    """실파일은 25초 간격×가격대 10단계 = 하루 34,560행·0.31MB → 전 종목 180GB(11/18 디스크 위험으로 큐 중단).
    E2 팩터는 일·시간 단위라 시간별·가격대별 평균만 저장한다(하루 240행, 약 100배 축소). percentage 는 "-5.00" 같은 소수 문자열."""
    df = parse("um_bookdepth", fixture_zip("bookdepth.csv"))
    assert df.columns == ["ts", "pct", "depth", "notional"]
    assert df["pct"].dtype == pl.Float64
    assert df["ts"].unique().sort().to_list() == [1704153600000, 1704157200000]  # 00:00:09·00:30:09 → 00:00, 01:00:09 → 01:00
    h0 = df.filter(pl.col("ts") == 1704153600000)
    assert h0["pct"].to_list() == [-5.0, -1.0, -0.2, 0.2, 1.0, 5.0]
    assert h0.filter(pl.col("pct") == -1.0)["depth"][0] == pytest.approx((1200.5 + 1000.5) / 2)
    assert h0.filter(pl.col("pct") == -1.0)["notional"][0] == pytest.approx((52e6 + 44e6) / 2)
    assert df.filter(pl.col("ts") == 1704157200000)["depth"].to_list() == [1100.0]


def test_parse_spot_klines_microseconds(fixture_zip):
    df = parse("spot_klines_1d", fixture_zip("spot_klines_us.csv"))  # 2025년~ 현물 ts 는 µs
    assert df["ts"].to_list() == [1735689600000, 1735776000000]
    assert df["close_ts"][0] == 1735775999999


def test_parse_aggtrades(fixture_zip):
    df = parse("um_aggtrades", fixture_zip("aggtrades.csv"))
    assert df.columns == ["agg_id", "price", "qty", "first_id", "last_id", "ts", "is_buyer_maker"]
    assert df["ts"][0] == 1704153600008 and df["is_buyer_maker"].to_list() == [False, True]


def test_partition_for():
    assert partition_for("um_klines_1d", "data/futures/um/monthly/klines/BTCUSDT/1d/BTCUSDT-1d-2024-01.zip") == \
        {"symbol": "BTCUSDT", "year": "2024", "month": "01"}
    assert partition_for("um_metrics", "data/futures/um/daily/metrics/BTCUSDT/BTCUSDT-metrics-2024-01-02.zip") == \
        {"symbol": "BTCUSDT", "date": "2024-01-02"}
    assert partition_for("um_funding", "data/futures/um/monthly/fundingRate/1000PEPEUSDT/1000PEPEUSDT-fundingRate-2023-05.zip") == \
        {"symbol": "1000PEPEUSDT", "year": "2023", "month": "05"}


@pytest.mark.network
def test_list_symbols_paginates():
    syms = list_symbols("um", "klines", "daily")
    assert len(syms) > 1000 and "BTCUSDT" in syms and "FTTUSDT" in syms  # 상폐 종목 포함


@pytest.mark.network
def test_download_checksum():
    b = download("data/futures/um/monthly/klines/BTCUSDT/1d/BTCUSDT-1d-2024-01.zip")
    assert parse("um_klines_1d", b).height == 31
