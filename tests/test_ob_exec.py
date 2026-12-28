import numpy as np

from research.ob_exec import passive, walk


def test_walk_within_and_beyond_best():
    assert walk(100.0, 10, 0.1, 5, 1) == 100.0
    # 10 @100 + 10 @100.1 + 5 @100.2 → 25개
    assert abs(walk(100.0, 10, 0.1, 25, 1) - (1000 + 1001 + 501) / 25) < 1e-9
    assert walk(100.0, 10, 0.1, 25, -1) < 100.0


def test_walk_uses_level_qty_beyond_best():
    # 최우선 1개뿐이어도 다음 단계는 lvl_q=100 → 11개는 1@100 + 10@100.1
    assert abs(walk(100.0, 1, 0.1, 11, 1, 100) - (100 + 10 * 100.1) / 11) < 1e-9


def test_event_starts_at_first_row_after_t0_not_stale_row():
    import polars as pl
    from research.ob_exec import Book, run_event
    # 이전 창(t=0) 중간가 50, 새 창(t=1000 이후) 중간가 100
    b = pl.DataFrame({"ts": [0, 1001, 1002], "bp": [49.9, 99.9, 99.9], "bq": [10.0] * 3,
                      "ap": [50.1, 100.1, 100.1], "aq": [10.0] * 3})
    tr = (np.array([2000]), np.array([100.1]), np.array([1.0]), np.array([False]))
    r = run_event(Book(b), tr, 1000, 100.0, 1)
    assert abs(r["spread_bp"] - 0.2 / 100 * 1e4) < 1e-6


def test_passive_buy_queue_then_through():
    ts = np.array([1, 2, 3, 4]); px = np.array([99.0, 99.0, 99.0, 98.9])
    q = np.array([3.0, 4.0, 2.0, 1.0]); bm = np.array([True, False, True, True])
    # 매수 지정가 99, 앞 대기 4. 매도주도(bm) 3 → 대기 1 남음, 매수주도는 무시, 매도주도 2 → 1 나에게, 98.9 관통 → 나머지 전부
    f = passive(99.0, 4.0, 5.0, 1, ts, px, q, bm, 0, 10)
    assert f[0] == (1.0, 99.0) and f[1] == (4.0, 99.0)
    # 시간 창 밖 체결은 무시
    assert passive(99.0, 4.0, 5.0, 1, ts, px, q, bm, 0, 2) == []
