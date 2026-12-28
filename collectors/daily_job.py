"""매일 09:30 KST(UTC 00:30) 에 작업 스케줄러가 부르는 진입점.

순서: 아카이브 증분(최근 3일) → 이번 달 보충(daily 폴더·REST 펀딩) → REST(OI·L/S) → CoinGecko → 틱 원본 정리
     → symbols(매월 1일엔 universe) → 패널 → 어제 파티션 검증 → 텔레그램 요약.
어느 단계가 실패해도 다음 단계로 간다. 실패 목록은 마지막에 한 번 보낸다.
"""
from __future__ import annotations

import shutil
import time
import traceback
from datetime import date, timedelta

import polars as pl

from collectors import agg_daily, aggtrades, backfill, coingecko, deribit, history, panel, recent, rest, universe, validate
from collectors.common import data_dir, exclusive_lock, flush_meta, log_run, partition_path, telegram

DAILY_ARCHIVE = ["um_metrics", "um_bookdepth"]           # daily 폴더가 원본인 데이터셋
MONTHLY_ARCHIVE = ["um_klines_1d", "um_klines_1h", "um_funding", "um_markprice_1h", "um_indexprice_1h",
                   "spot_klines_1d"]  # 새 monthly 파일(지난달분)이 올라왔는지 확인. spot 1h 는 11/18 삭제(일 단위 전략엔 불필요, 3.8GB)


def disk_free_gb() -> float:
    return shutil.disk_usage(data_dir()).free / 1e9


def _active() -> tuple[list[str], list[str]]:
    sym = pl.read_parquet(data_dir() / "meta/symbols.parquet")
    active = sym.filter(pl.col("status") == "TRADING")["symbol"].to_list()
    spot = sym.filter((pl.col("status") == "TRADING") & pl.col("has_spot"))["base"].map_elements(
        lambda b: f"{b}USDT", return_dtype=pl.Utf8).unique().to_list()
    return active, spot


def step_archive() -> None:
    since_day = (date.today() - timedelta(days=3)).isoformat()
    since_month = (date.today().replace(day=1) - timedelta(days=1)).strftime("%Y-%m")
    with exclusive_lock("backfill") as got:
        if not got:
            raise RuntimeError("백필이 실행 중이라 아카이브 단계를 건너뜀 (.backfill.lock)")
        for ds in DAILY_ARCHIVE:
            backfill.run(ds, since=since_day, usdt_only=(ds == "um_bookdepth"))  # bookDepth 아카이브엔 USDC 페어 80개가 섞여 있음
        for ds in MONTHLY_ARCHIVE:
            backfill.run(ds, since=since_month)


def step_recent() -> None:
    active, spot = _active()
    print(recent.run_all(active, spot), flush=True)


def step_rest() -> None:
    print(rest.daily(), flush=True)


def step_coingecko() -> None:
    print(coingecko.daily(days="7"), flush=True)


def step_ext() -> None:  # 11/18 보조 출처: BTC/ETH 장기 일봉, Deribit DVOL (전체 재수집, 요청 수십 번)
    print(history.run(), deribit.run(), flush=True)


def step_prune() -> None:
    print({"pruned_raw_ticks": aggtrades.prune_raw()}, flush=True)


def step_universe() -> None:
    universe.build_symbols()
    if date.today().day == 1 or not (data_dir() / "meta/universe_monthly.parquet").exists():
        universe.build_monthly()


def step_panel() -> None:
    for ds in agg_daily.SQL:  # 심볼/일 파티션 증분 집계(새 날짜 파일만) → 패널은 집계 파일 조인
        agg_daily.build(ds)
    panel.build_daily()
    panel.build_hourly(date.today().year)


def step_validate() -> None:
    y = date.today() - timedelta(days=1)
    problems = []
    for ds in ("um_metrics", "um_bookdepth"):
        for p in (data_dir() / "raw" / ds).glob(f"symbol=*/date={y.isoformat()}.parquet"):
            msgs = validate.check(ds, pl.read_parquet(p))
            if msgs:
                problems.append(f"{ds}/{p.parent.name}: {'; '.join(msgs)}")
    part = {"symbol": "BTCUSDT", "year": y.strftime("%Y"), "month": y.strftime("%m")}
    p = partition_path("um_klines_1h", part)
    if p.exists():
        msgs = validate.check("um_klines_1h", pl.read_parquet(p))
        if msgs:
            problems.append(f"um_klines_1h/BTCUSDT: {'; '.join(msgs)}")
    log_run("validate", y.isoformat(), len(problems), "ok" if not problems else "warn", 0, " | ".join(problems)[:500])
    if problems:
        print("validate:", *problems[:10], sep="\n  ", flush=True)


STEPS = [("archive", step_archive), ("recent", step_recent), ("rest", step_rest), ("coingecko", step_coingecko),
         ("ext", step_ext), ("prune", step_prune), ("universe", step_universe), ("panel", step_panel),
         ("validate", step_validate)]


def main() -> list[str]:
    t0 = time.time()
    failed: list[str] = []
    for name, fn in STEPS:
        t1 = time.time()
        try:
            fn()
            log_run("daily_job", name, 0, "ok", time.time() - t1)
        except Exception as e:  # noqa: BLE001 — 한 단계 실패가 다음 단계를 막으면 안 된다
            failed.append(name)
            log_run("daily_job", name, 0, "error", time.time() - t1, repr(e)[:200])
            print(f"[daily_job] {name} failed:\n{traceback.format_exc()}", flush=True)
    summary = (f"crypto daily_job {date.today()}: {len(STEPS) - len(failed)}/{len(STEPS)} ok, "
               f"{(time.time() - t0) / 60:.0f}min, disk free {disk_free_gb():.0f}GB"
               + (f", FAILED: {', '.join(failed)}" if failed else ""))
    flush_meta()
    telegram(summary)
    return failed


if __name__ == "__main__":
    main()
