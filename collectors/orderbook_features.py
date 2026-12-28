"""부분 호가(depth20) 스냅샷 → 피처, 그리고 1분 집계.

obi_k = (Σbid_k − Σask_k) / (Σbid_k + Σask_k)   (수량 기준)
wap1  = (bid1_p·ask1_q + ask1_p·bid1_q) / (bid1_q + ask1_q)
"""
from __future__ import annotations

from collections import defaultdict


def features(bids: list[tuple[float, float]], asks: list[tuple[float, float]]) -> dict:
    """bids 는 높은 가격부터, asks 는 낮은 가격부터 정렬된 (price, qty) 목록."""
    b1p, b1q = bids[0]
    a1p, a1q = asks[0]
    mid = (b1p + a1p) / 2
    out = {
        "mid": mid,
        "spread_bps": (a1p - b1p) / mid * 1e4,
        "wap1": (b1p * a1q + a1p * b1q) / (b1q + a1q),
    }
    for k in (1, 5, 20):
        bd = sum(q for _, q in bids[:k])
        ad = sum(q for _, q in asks[:k])
        out[f"obi{k}"] = (bd - ad) / (bd + ad) if bd + ad else 0.0
        if k in (5, 20):
            out[f"bid_depth{k}"] = bd
            out[f"ask_depth{k}"] = ad
    return out


class MinuteAgg:
    """분 안의 피처들을 모아 *_mean, *_last, n_updates 로 요약한다. 비어 있으면 None."""

    def __init__(self) -> None:
        self._sum: dict[str, float] = defaultdict(float)
        self._last: dict[str, float] = {}
        self._n = 0

    def add(self, ts_ms: int, feat: dict) -> None:
        for k, v in feat.items():
            self._sum[k] += v
            self._last[k] = v
        self._n += 1

    def flush(self, minute_ts: int) -> dict | None:
        if self._n == 0:
            return None
        out = {"ts": minute_ts, "n_updates": self._n}
        for k in self._last:
            out[f"{k}_mean"] = self._sum[k] / self._n
            out[f"{k}_last"] = self._last[k]
        self._sum.clear()
        self._last.clear()
        self._n = 0
        return out
