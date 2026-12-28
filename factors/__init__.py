"""팩터 1개 = 파일 1개. compute(prepped) -> [date, symbol, value], SIGN(+1 롱 / −1 숏).
REGISTRY 순서 = 팩터 명세 번호 순. PRICE_ONLY = 현물 일봉(시총·OI 없음) 역사 검증에 쓸 수 있는 팩터."""
from __future__ import annotations

from collections.abc import Callable

import polars as pl

from factors import amihud, ivol_30d, log_mcap, max_ret_30d, ret_1w, ret_4w, ret_12w_ex1w, spread_cs, turnover

_MODULES = [ret_1w, ret_4w, ret_12w_ex1w, log_mcap, turnover, amihud, ivol_30d, max_ret_30d, spread_cs]
REGISTRY: dict[str, tuple[Callable[[pl.DataFrame], pl.DataFrame], int]] = {
    m.__name__.rsplit(".", 1)[-1]: (m.compute, m.SIGN) for m in _MODULES}
PRICE_ONLY = ["ret_1w", "ret_4w", "ret_12w_ex1w", "ivol_30d", "max_ret_30d", "spread_cs"]


def compute_all(prepped: pl.DataFrame, names: list[str] | None = None) -> dict[str, pl.DataFrame]:
    return {n: REGISTRY[n][0](prepped) for n in (names or REGISTRY)}
