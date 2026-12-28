"""펀딩 캐리 v1 백테스트 . 합성 데이터로 핵심 규칙만 검증."""
from datetime import date, timedelta

import polars as pl
import pytest

from backtest import funding_carry as fc

DAY = 86_400_000


def _ms(d: date, h: int = 0) -> int:
    return (d - date(1970, 1, 1)).days * DAY + h * 3_600_000


def test_daily_funding_credits_midnight_settlement_to_previous_day():
    d = date(2024, 1, 2)
    raw = pl.DataFrame({"symbol": ["AUSDT"] * 4,
                        "ts": [_ms(d, 8), _ms(d, 16), _ms(d + timedelta(1), 0), _ms(d + timedelta(1), 8)],
                        "funding_rate": [0.0001, 0.0002, 0.0003, -0.0001]})
    f = fc.daily_funding(raw)
    r = f.filter(pl.col("date") == d).row(0, named=True)
    assert r["fund_day"] == pytest.approx(0.0006)  # 08:00·16:00 + 다음날 00:00 정산은 전날 보유분
    assert r["last_rate"] == pytest.approx(0.0003) and r["neg_streak"] == 0
    r2 = f.filter(pl.col("date") == d + timedelta(1)).row(0, named=True)
    assert r2["fund_day"] == pytest.approx(-0.0001) and r2["neg_streak"] == 1


def _synthetic(days: int = 40, rate: float = 0.001):
    """A: 매일 펀딩 rate×3 (연 100%+) → 진입 대상. B: 펀딩 0 → 대상 아님. 가격은 전부 1.0 고정(베이시스 0)."""
    d0 = date(2024, 1, 1)
    dates = [d0 + timedelta(i) for i in range(days)]
    fund = pl.DataFrame({"symbol": [s for s in ("AUSDT", "BUSDT") for _ in dates for _ in range(3)],
                         "ts": [_ms(d, h) for _ in range(2) for d in dates for h in (0, 8, 16)],
                         "funding_rate": [rate] * (3 * days) + [0.0] * (3 * days)}
                        ).filter(pl.col("ts") >= _ms(d0, 8))  # 1/1 00:00 정산은 12/31 보유분이라 제외
    px = pl.DataFrame({"date": dates * 2, "symbol": ["AUSDT"] * days + ["BUSDT"] * days,
                       "open": 1.0, "close": 1.0, "spot_open": 1.0, "spot_close": 1.0, "listed": True, "quote_volume": 1.0})
    uni = pl.DataFrame({"month": ["2024-01", "2024-01", "2024-02", "2024-02"],
                        "symbol": ["AUSDT", "BUSDT", "AUSDT", "BUSDT"], "rank": [1, 2, 1, 2]})
    return fund, px, uni


def test_simulate_enters_after_7_days_and_earns_funding_minus_fees():
    fund, px, uni = _synthetic()
    cfg = {**fc.DEFAULT, "entry_ann": 0.08, "exit_ann": 0.02, "n_slots": 5}
    daily, trades = fc.simulate(fc.daily_funding(fund), px, uni, cfg)
    assert trades.height == 1 and trades["symbol"][0] == "AUSDT"  # B 는 펀딩 0 → 미진입
    # 첫 7일 평균이 생기는 날(1/7 종가 기준 판단) 다음 봉 = 1/8 시가 진입
    assert trades["entry_date"][0] == date(2024, 1, 8)
    n = cfg["capital"] / (2 * cfg["n_slots"])  # 명목 100 당 자본 200
    day1 = daily.filter(pl.col("date") == date(2024, 1, 8)).row(0, named=True)
    assert day1["funding"] == pytest.approx(n * 0.003)  # 하루 3회 × 0.001, 숏이 수취
    assert day1["fees"] == pytest.approx(-n * cfg["fee_entry"]) and day1["basis"] == pytest.approx(0.0)
    assert daily.filter(pl.col("date") < date(2024, 1, 8))["n_pos"].sum() == 0


def test_simulate_exits_on_two_negative_settlements():
    fund, px, uni = _synthetic()
    flip = pl.when((pl.col("symbol") == "AUSDT") & (pl.col("ts") >= _ms(date(2024, 1, 20), 8))).then(-0.001) \
             .otherwise(pl.col("funding_rate")).alias("funding_rate")
    daily, trades = fc.simulate(fc.daily_funding(fund.with_columns(flip)), px, uni, fc.DEFAULT)
    # 1/20 08:00·16:00 두 번 음수 → 1/20 종가 판단 → 1/21 시가 청산 (7일 평균은 아직 양수)
    assert trades["exit_date"][0] == date(2024, 1, 21) and trades["exit_reason"][0] == "neg_funding"


def test_missing_spot_close_means_zero_basis_not_naked_short():
    """실데이터 1차 실행(11/18): 패널 spot_close 가 비어 있어 현물 레그가 멈추고 선물 숏만 평가됨(MDD −70%).
    현물 종가가 없는 날은 베이시스 변동 0 으로 두고, 선물이 움직여도 손익에 반영하지 않는다."""
    fund, px, uni = _synthetic()
    px = px.with_columns(
        pl.when(pl.col("date") >= date(2024, 1, 10)).then(2.0).otherwise(pl.col("close")).alias("close"),
        pl.when(pl.col("date") >= date(2024, 1, 10)).then(None).otherwise(pl.col("spot_close")).alias("spot_close"))
    daily, _ = fc.simulate(fc.daily_funding(fund), px, uni, fc.DEFAULT)
    day = daily.filter(pl.col("date") == date(2024, 1, 10)).row(0, named=True)
    assert day["n_pos"] == 1 and day["basis"] == pytest.approx(0.0)


def test_zero_volume_zombie_candles_force_delist_exit():
    """DEGOUSDT 2026-04-21 선물 상폐 뒤 거래량 0·가격 고정 캔들이 이어지는데 현물은 계속 하락 → 가짜 베이시스 −12.6%(11/18 실측).
    거래량 0 인 날은 상폐로 보고 직전 종가에 강제 청산(베이시스 0, 슬리피지 2배)."""
    fund, px, uni = _synthetic()
    zombie = (pl.col("symbol") == "AUSDT") & (pl.col("date") >= date(2024, 1, 15))
    px = px.with_columns(pl.when(zombie).then(0.0).otherwise(pl.col("quote_volume")).alias("quote_volume"),
                         pl.when(zombie).then(0.5).otherwise(pl.col("spot_close")).alias("spot_close"))
    daily, trades = fc.simulate(fc.daily_funding(fund), px, uni, fc.DEFAULT)
    assert trades["exit_date"][0] == date(2024, 1, 15) and trades["exit_reason"][0] == "delisted"
    assert daily.filter(pl.col("date") >= date(2024, 1, 15))["basis"].abs().sum() == pytest.approx(0.0)
