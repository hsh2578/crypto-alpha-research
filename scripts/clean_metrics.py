"""이미 받아 둔 um_metrics 파티션에 parse 의 정리 규칙을 소급 적용한다 (1회성, 멱등).

- 같은 ts 중복 행 제거 (2020-09~2021-05 아카이브 파일은 모든 행이 두 번 들어 있음)
- oi <= 0 → oi, oi_value null (바이낸스 글리치, 481행/24일 in BTC)

python scripts/clean_metrics.py          # 전체
python scripts/clean_metrics.py BTCUSDT  # 한 종목
돌고 있는 백필과 같이 실행해도 된다: 2분 이상 지난 완성 파일만 건드리고, 백필은 이미 있는 파티션을 다시 쓰지 않는다.
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import polars as pl

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from collectors.archive import clean_metrics  # noqa: E402
from collectors.common import data_dir  # noqa: E402


def main(symbol: str | None) -> None:
    root = data_dir() / "raw/um_metrics"
    files = sorted((root / f"symbol={symbol}").glob("*.parquet")) if symbol else sorted(root.glob("symbol=*/*.parquet"))
    changed = 0
    t0 = time.time()
    for i, f in enumerate(files, 1):
        if time.time() - f.stat().st_mtime < 120:
            continue
        df = pl.read_parquet(f)
        out = clean_metrics(df)
        if out.height != df.height or out["oi"].null_count() != df["oi"].null_count():
            tmp = f.with_suffix(f".{os.getpid()}.tmp")
            out.write_parquet(tmp, compression="zstd")
            os.replace(tmp, f)
            changed += 1
        if i % 20000 == 0:
            print(f"  {i}/{len(files)} changed={changed} {time.time()-t0:.0f}s", flush=True)
    print(f"done: {len(files)} files, {changed} rewritten, {time.time()-t0:.0f}s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
