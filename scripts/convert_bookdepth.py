"""이미 받아 둔 um_bookdepth 원본(25초 간격) 파티션을 시간 집계로 소급 변환한다 (1회성, 멱등).

11/18 07:35: 원본 그대로 256k 파일·80GB 를 받은 시점에 D: 여유 52GB → 큐 중단. 파서는 이제 시간 집계로 저장하므로
받아 둔 파일도 같은 모양으로 맞춘다(약 100배 축소). USDT 가 아닌 페어(USDC 80종목) 디렉터리는 지운다.

python scripts/convert_bookdepth.py          # 전체
python scripts/convert_bookdepth.py BTCUSDT  # 한 종목
"""
from __future__ import annotations

import os
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import polars as pl

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from collectors.archive import aggregate_bookdepth  # noqa: E402
from collectors.common import data_dir  # noqa: E402

ROOT = data_dir() / "raw/um_bookdepth"


def convert(f: Path) -> bool:
    df = pl.read_parquet(f)
    out = aggregate_bookdepth(df)
    if out.height == df.height:  # 이미 집계된 파일
        return False
    tmp = f.with_suffix(f".{os.getpid()}.tmp")
    out.write_parquet(tmp, compression="zstd")
    os.replace(tmp, f)
    return True


def main(symbol: str | None) -> None:
    if symbol is None:
        for d in ROOT.glob("symbol=*"):
            if not d.name.endswith("USDT"):
                shutil.rmtree(d)
                print(f"removed {d.name}", flush=True)
    files = sorted((ROOT / f"symbol={symbol}").glob("*.parquet")) if symbol else sorted(ROOT.glob("symbol=*/*.parquet"))
    t0, changed = time.time(), 0
    with ThreadPoolExecutor(8) as ex:
        for i, ok in enumerate(ex.map(convert, files), 1):
            changed += ok
            if i % 10000 == 0:
                print(f"  {i}/{len(files)} changed={changed} {time.time()-t0:.0f}s", flush=True)
    print(f"done: {len(files)} files, changed={changed}, {time.time()-t0:.0f}s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
