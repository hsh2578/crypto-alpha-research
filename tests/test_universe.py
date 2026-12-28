from datetime import date, timedelta

import polars as pl
import pytest

from collectors import universe
from collectors.common import write_partition
from collectors.universe import build_monthly, build_symbols, current_top

DAY = 86_400_000


def _ms(d: str) -> int:
    return int((date.fromisoformat(d) - date(1970, 1, 1)).days) * DAY


@pytest.fixture
def seed_klines(tmp_data_dir):
    """심볼별 (시작일, 종료일, 일 거래대금) 으로 um_klines_1d 월 파티션을 만든다."""

    def _seed(spec: dict[str, tuple[str, str, float]]):
        for sym, (start, end, qv) in spec.items():
            d0, d1 = date.fromisoformat(start), date.fromisoformat(end)
            rows = [{"ts": _ms(str(d0 + timedelta(i))), "open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0,
                     "volume": qv, "close_ts": 0, "quote_volume": qv, "trades": 1,
                     "taker_buy_volume": 0.0, "taker_buy_quote_volume": 0.0}
                    for i in range((d1 - d0).days + 1)]
            df = pl.DataFrame(rows).with_columns(
                pl.from_epoch("ts", time_unit="ms").dt.strftime("%Y").alias("y"),
                pl.from_epoch("ts", time_unit="ms").dt.strftime("%m").alias("m"))
            for (y, m), g in df.group_by(["y", "m"]):
                write_partition(g.drop("y", "m"), "um_klines_1d", {"symbol": sym, "year": y, "month": m})

    return _seed


@pytest.fixture
def fake_exchange_info(monkeypatch):
    def _install(trading: list[str], overrides: dict[str, dict] | None = None):
        info = {"symbols": [{"symbol": s, "baseAsset": s[:-4], "quoteAsset": "USDT", "status": "TRADING",
                             "contractType": "PERPETUAL", "underlyingType": "COIN", "underlyingSubType": ["Crypto"],
                             "onboardDate": 1, "deliveryDate": 4133404800000, **(overrides or {}).get(s, {})}
                            for s in trading]}
        monkeypatch.setattr(universe, "fetch_exchange_info", lambda: info)

    return _install


SPEC = {"AAAUSDT": ("2023-01-01", "2023-06-15", 100.0),
        "BBBUSDT": ("2023-01-01", "2024-03-01", 300.0),
        "CCCUSDT": ("2023-01-01", "2024-03-01", 200.0)}


def test_delisted_symbol_excluded_after_delist(seed_klines, fake_exchange_info):
    seed_klines(SPEC)
    fake_exchange_info(["BBBUSDT", "CCCUSDT"])
    build_symbols()
    um = build_monthly(top_ns=(2,))
    assert "AAAUSDT" in um.filter(pl.col("month") == "2023-06")["symbol"].to_list()
    assert "AAAUSDT" not in um.filter(pl.col("month") == "2023-08")["symbol"].to_list()


def test_monthly_uses_previous_month_volume(seed_klines, fake_exchange_info):
    seed_klines(SPEC)
    fake_exchange_info(["BBBUSDT", "CCCUSDT"])
    build_symbols()
    um = build_monthly(top_ns=(2,))
    feb = um.filter(pl.col("month") == "2024-02").sort("rank")
    assert feb["symbol"].to_list() == ["BBBUSDT", "CCCUSDT"]
    assert feb["prev_month_quote_volume"][0] == pytest.approx(300.0 * 31)  # 2024-01 합
    assert feb["in_top2"].to_list() == [True, True]
    assert "in_top2" in um.columns


def test_symbols_marks_delisted(seed_klines, fake_exchange_info):
    seed_klines(SPEC)
    fake_exchange_info(["BBBUSDT", "CCCUSDT"])
    s = build_symbols()
    a = s.filter(pl.col("symbol") == "AAAUSDT")
    assert a["delisted"][0] is True and a["last_date"][0] == date(2023, 6, 15) and a["base"][0] == "AAA"
    assert s.filter(pl.col("symbol") == "BBBUSDT")["delisted"][0] is False
    assert s.filter(pl.col("symbol") == "BBBUSDT")["status"][0] == "TRADING"


def test_current_top(seed_klines, fake_exchange_info):
    seed_klines(SPEC)
    fake_exchange_info(["BBBUSDT", "CCCUSDT"])
    build_symbols()
    build_monthly(top_ns=(1, 2))
    assert current_top(1) == ["BBBUSDT"]


def test_universe_excludes_tradfi_stablecoin_and_young_listings(seed_klines, fake_exchange_info):
    """오픈소스·논문 공통 규칙(research/universe_criteria.md): 전통자산 토큰(주식·FX·금)·스테이블코인 제외,
    상장 30일 미만 종목은 다음 달부터. 실데이터: XAG(은) 2026-02 9위, PAXG(금) 15개월, 신규 상장 82종목-월이 첫 달에 들어왔음."""
    seed_klines({**SPEC,
                 "XAGUSDT": ("2023-01-01", "2024-03-01", 900.0),     # 은 선물(TRADIFI_PERPETUAL)
                 "USDCUSDT": ("2023-01-01", "2024-03-01", 800.0),    # 스테이블코인
                 "NEWUSDT": ("2024-01-05", "2024-03-01", 500.0)})    # 1월 27일 거래(20일 규칙 통과) but 2/1 기준 27일 < 30일
    fake_exchange_info(["BBBUSDT", "CCCUSDT", "XAGUSDT", "USDCUSDT", "NEWUSDT"],
                       {"XAGUSDT": {"contractType": "TRADIFI_PERPETUAL", "underlyingType": "COMMODITY",
                                    "underlyingSubType": ["TradFi"]}})
    build_symbols()
    um = build_monthly(top_ns=(2,))
    feb = um.filter(pl.col("month") == "2024-02").sort("rank")["symbol"].to_list()
    assert feb == ["BBBUSDT", "CCCUSDT"]  # XAG·USDC 는 영구 제외, NEW 는 상장 30일 미만이라 2월 제외
    mar = um.filter(pl.col("month") == "2024-03").sort("rank")["symbol"].to_list()
    assert mar == ["NEWUSDT", "BBBUSDT", "CCCUSDT"]  # 3월부터 들어옴(상장 56일)


def test_zero_volume_zombie_candles_do_not_extend_life(seed_klines, fake_exchange_info):
    """아카이브는 상폐 뒤에도 거래량 0 캔들을 몇 년씩 발행한다(237종목·68,697일, FTT 는 2022-11 상폐인데 2026-10 까지).
    상장 기간(first/last_date)과 전월 거래일 수는 거래량>0 인 날로만 센다."""
    seed_klines(SPEC)
    seed_klines({"AAAUSDT": ("2023-07-01", "2024-03-01", 0.0)})  # 상폐 후 좀비 캔들
    fake_exchange_info(["BBBUSDT", "CCCUSDT"])
    s = build_symbols()
    assert s.filter(pl.col("symbol") == "AAAUSDT")["last_date"][0] == date(2023, 6, 15)
    um = build_monthly(top_ns=(2,))
    assert "AAAUSDT" not in um.filter(pl.col("month") == "2023-09")["symbol"].to_list()  # 8월 좀비 31일은 거래일이 아님


def test_universe_excludes_non_usdt_quote(seed_klines, fake_exchange_info):
    seed_klines({**SPEC, "BTCUSDC": ("2023-01-01", "2024-03-01", 999.0)})
    fake_exchange_info(["BBBUSDT", "CCCUSDT", "BTCUSDC"])
    build_symbols()
    um = build_monthly(top_ns=(2,))
    assert "BTCUSDC" not in um["symbol"].to_list()  # USDC 페어는 USDT 유니버스에서 제외
