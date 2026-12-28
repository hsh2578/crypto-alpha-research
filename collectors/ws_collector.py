"""바이낸스 선물 WebSocket 상시 수집기 (키 불필요).

- !forceOrder@arr        → raw/ws_liquidations/date=.parquet          (전 종목. 종목당 1초 1건만 옴)
- <sym>@depth20@100ms    → raw/ws_orderbook_1m/date=/symbol=.parquet  (상위 50, 1분 피처)
                           BTC·ETH 는 raw/ws_orderbook_raw_1s/symbol=/date=.parquet (1초 마지막 스냅샷)
- <sym>@trade            → raw/ws_trades_1m/date=/symbol=.parquet     (상위 50, 1분 집계)
  (2026-11-17 실측: 이 네트워크에서 @aggTrade·@markPrice·@forceOrder 는 구독은 되지만 데이터가 오지 않았다.
   @trade·@depth·@bookTicker 는 정상. 청산은 구독을 유지하고 2분간 0건이면 경고를 남긴다.)

하루 파일 하나(UTC). 1분 또는 5,000행마다 그날 버퍼 전체를 덮어쓴다 → 프로세스가 죽어도 마지막 flush 까지 남는다.
끊김은 meta/gaps 에 disconnected 로, 월초 구독 교체로 빠진 종목은 unsubscribed 로 기록.

python -m collectors.ws_collector [--symbols BTCUSDT,ETHUSDT] [--no-orderbook]
"""
from __future__ import annotations

import argparse
import asyncio
import json
import time
from collections import defaultdict
from datetime import datetime, timedelta, timezone

import polars as pl
import websockets

from collectors.common import data_dir, log_gap, now_ms, partition_path, telegram, write_partition
from collectors.orderbook_features import MinuteAgg, features

WS = "wss://fstream.binance.com/stream?streams="
# 1초 원본 저장 대상: BTC·ETH + 시장중립 북이 2026-05~11 에 자주 보유한 상위 50 종목(호가 프로젝트용, 11/26).
# 롱(대형)은 안정적, 숏(소형)은 자주 바뀌므로 월 1회 다시 고른다. 상위 50 밖으로 빠지면 구독이 안 돼 자동으로 저장 안 됨.
RAW_SYMBOLS = {"BTCUSDT", "ETHUSDT",
               "XRPUSDT", "BNBUSDT", "LTCUSDT", "SOLUSDT", "DOGEUSDT", "BCHUSDT", "LINKUSDT", "ADAUSDT", "AVAXUSDT", "DOTUSDT",
               "AKEUSDT", "APRUSDT", "USUSDT", "龙虾USDT", "BRUSDT", "BTWUSDT", "AGTUSDT", "JCTUSDT", "AINUSDT", "QUSDT"}
STREAMS_PER_CONN = 100
RECONNECT_EVERY_S = 23 * 3600


def day_of(ts_ms: int) -> str:
    return datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d")


def hour_of(ts_ms: int) -> str:
    return datetime.fromtimestamp(ts_ms / 1000, tz=timezone.utc).strftime("%H")


def record_startup_gap(now: int, min_gap_ms: int = 120_000) -> None:
    """재시작 시: 마지막으로 저장된 체결 1분 집계 ts 부터 지금까지를 결측으로 기록(크래시·재부팅 구간)."""
    root = data_dir() / "raw/ws_trades_1m"
    last = None
    for d in (day_of(now), day_of(now - 86_400_000)):
        folder = root / f"date={d}"
        files = list(folder.glob("*.parquet")) if folder.exists() else []
        if files:
            last = max(pl.read_parquet(f, columns=["ts"])["ts"].max() for f in files)
            break
    if last is not None and now - last > min_gap_ms:
        log_gap("ws_collector", "*", int(last), now, "disconnected")


def parse_liquidation(msg: dict) -> dict:
    o = msg["o"]
    price, qty = float(o["ap"]), float(o["q"])
    return {"ts": int(o["T"]), "symbol": o["s"], "side": o["S"], "price": price, "qty": qty,
            "quote_qty": price * qty, "order_status": o["X"]}


def parse_trade(msg: dict) -> dict:
    price, qty = float(msg["p"]), float(msg["q"])
    return {"ts": int(msg["T"]), "symbol": msg["s"], "price": price, "qty": qty,
            "quote_qty": price * qty, "taker_buy": not msg["m"]}  # m=True 면 매수자가 메이커 → 테이커 매도


class DailyWriter:
    """파티션별 메모리 버퍼. 주기적으로 그날 파일 전체를 덮어쓴다(append 없음 → 중복 없음)."""

    def __init__(self, dataset: str, partition_fn, flush_rows: int = 5000, flush_s: float = 60.0):
        self.dataset, self.partition_fn = dataset, partition_fn
        self.flush_rows, self.flush_s = flush_rows, flush_s
        self._buf: dict[tuple, list[dict]] = {}
        self._dirty: set[tuple] = set()
        self._last_flush = time.time()

    def add(self, row: dict) -> None:
        key = tuple(self.partition_fn(row).items())  # 순서 유지: spec 의 symbol=/date= 레이아웃
        if key not in self._buf:
            # 재시작·늦게 도착한 메시지: 이미 있는 그날 파일을 버퍼에 먼저 올려 덮어쓰기로 잃지 않게 한다
            path = partition_path(self.dataset, dict(key))
            self._buf[key] = pl.read_parquet(path).to_dicts() if path.exists() else []
        self._buf[key].append(row)
        self._dirty.add(key)
        if len(self._buf[key]) % self.flush_rows == 0:
            try:
                self.flush()
            except Exception as e:  # noqa: BLE001 — 파일 잠김(PermissionError 등)이 수집 루프를 끊으면 안 된다
                print(f"[flush:{self.dataset}] {e!r}", flush=True)

    @staticmethod
    def _stale(key: tuple, now: int) -> bool:
        d = dict(key)
        cur = (day_of(now), hour_of(now) if "hour" in d else "")
        return (d.get("date", cur[0]), d.get("hour", "")) < cur

    def flush(self) -> None:
        now = now_ms()
        for key in list(self._dirty):
            write_partition(pl.DataFrame(self._buf[key]), self.dataset, dict(key))
        self._dirty.clear()
        # 지난 날짜·시간 버퍼는 메모리에서 비운다 (파일은 이미 완성). raw_1s 는 시간 파티션이라 버퍼가 1시간치로 제한됨
        for key in list(self._buf):
            if self._stale(key, now):
                del self._buf[key]
        self._last_flush = time.time()

    def close(self) -> None:
        self.flush()


class GapTracker:
    def __init__(self, dataset: str, symbol: str = "*"):
        self.dataset, self.symbol = dataset, symbol
        self._since: int | None = None

    def disconnected(self, ts_ms: int) -> None:
        if self._since is None:
            self._since = ts_ms

    def reconnected(self, ts_ms: int) -> None:
        if self._since is not None:
            log_gap(self.dataset, self.symbol, self._since, ts_ms, "disconnected")
            self._since = None


class Collector:
    def __init__(self, symbols: list[str], orderbook: bool = True):
        self.symbols, self.orderbook = symbols, orderbook
        self.liq = DailyWriter("ws_liquidations", lambda r: {"date": day_of(r["ts"])})
        self.ob1m = DailyWriter("ws_orderbook_1m", lambda r: {"date": day_of(r["ts"]), "symbol": r["symbol"]})
        self.ob1s = DailyWriter("ws_orderbook_raw_1s", lambda r: {"symbol": r["symbol"], "date": day_of(r["ts"]),
                                                                  "hour": hour_of(r["ts"])})
        self.tr1m = DailyWriter("ws_trades_1m", lambda r: {"date": day_of(r["ts"]), "symbol": r["symbol"]})
        self._ob_agg: dict[str, MinuteAgg] = defaultdict(MinuteAgg)
        self._ob_minute: dict[str, int] = {}
        self._ob_last_sec: dict[str, int] = {}
        self._tr: dict[str, dict] = {}
        self._tr_minute: dict[str, int] = {}
        self.reconnects = 0
        self.counts: dict[str, int] = defaultdict(int)
        self._resubscribe = asyncio.Event()

    # ---- 메시지 처리 ----
    def on_message(self, raw: str) -> None:
        m = json.loads(raw)
        stream, data = m.get("stream", ""), m.get("data", m)
        if stream.endswith("forceOrder") or data.get("e") == "forceOrder":
            self.counts["liq"] += 1
            self.liq.add(parse_liquidation(data))
        elif "@depth" in stream:
            self._on_depth(stream.split("@")[0].upper(), data)
        elif data.get("e") in ("trade", "aggTrade"):
            self._on_trade(parse_trade(data))

    def _on_depth(self, symbol: str, d: dict) -> None:
        ts = int(d.get("E") or d.get("T") or now_ms())
        bids = [(float(p), float(q)) for p, q in d["b"]]
        asks = [(float(p), float(q)) for p, q in d["a"]]
        if not bids or not asks:
            return
        f = features(bids, asks)
        minute = ts - ts % 60_000
        prev = self._ob_minute.get(symbol)
        if prev is not None and minute != prev:
            row = self._ob_agg[symbol].flush(prev)
            if row:
                self.ob1m.add({"symbol": symbol, **row})
        self._ob_minute[symbol] = minute
        self._ob_agg[symbol].add(ts, f)
        if symbol in RAW_SYMBOLS:
            sec = ts - ts % 1000
            if self._ob_last_sec.get(symbol) != sec:
                self._ob_last_sec[symbol] = sec
                row = {"ts": sec, "symbol": symbol}
                for i, (p, q) in enumerate(bids[:20], 1):
                    row[f"bp{i}"], row[f"bq{i}"] = p, q
                for i, (p, q) in enumerate(asks[:20], 1):
                    row[f"ap{i}"], row[f"aq{i}"] = p, q
                self.ob1s.add(row)

    def _on_trade(self, t: dict) -> None:
        s, minute = t["symbol"], t["ts"] - t["ts"] % 60_000
        prev = self._tr_minute.get(s)
        if prev is not None and minute != prev:
            self.tr1m.add(self._tr.pop(s))
        if s not in self._tr:
            self._tr[s] = {"ts": minute, "symbol": s, "volume": 0.0, "quote_volume": 0.0,
                           "taker_buy_volume": 0.0, "taker_sell_volume": 0.0, "trades": 0, "cvd": 0.0}
        self._tr_minute[s] = minute
        a = self._tr[s]
        a["volume"] += t["qty"]
        a["quote_volume"] += t["quote_qty"]
        a["trades"] += 1
        if t["taker_buy"]:
            a["taker_buy_volume"] += t["qty"]
            a["cvd"] += t["qty"]
        else:
            a["taker_sell_volume"] += t["qty"]
            a["cvd"] -= t["qty"]

    def refresh_symbols(self, new: list[str]) -> list[str]:
        """월초 유니버스 교체. 빠진 종목은 unsubscribed 로 기록하고 목록을 바꾼다. 재연결은 호출자가 한다."""
        removed = [s for s in self.symbols if s not in new]
        now = now_ms()
        for s in removed:
            log_gap("ws_orderbook_1m", s, now, now, "unsubscribed")
            log_gap("ws_trades_1m", s, now, now, "unsubscribed")
        self.symbols = list(new)
        return removed

    # ---- 연결 ----
    def stream_groups(self) -> list[list[str]]:
        streams = ["!forceOrder@arr"]
        for s in self.symbols:
            streams.append(f"{s.lower()}@trade")
            if self.orderbook:
                streams.append(f"{s.lower()}@depth20@100ms")
        return [streams[i:i + STREAMS_PER_CONN] for i in range(0, len(streams), STREAMS_PER_CONN)]

    async def run_group(self, streams: list[str], idx: int) -> None:
        gap = GapTracker(f"ws_group{idx}")
        backoff = 1
        while True:
            started = time.time()
            try:
                async with websockets.connect(WS + "/".join(streams), ping_interval=20, ping_timeout=20,
                                              max_queue=4096) as ws:
                    gap.reconnected(now_ms())
                    backoff = 1
                    async for raw in ws:
                        self.on_message(raw)
                        if time.time() - started > RECONNECT_EVERY_S or self._resubscribe.is_set():
                            break  # 24시간 강제 종료 전 선제 재연결 / 월초 구독 교체
                if self._resubscribe.is_set():
                    return
                gap.disconnected(now_ms())  # 서버가 정상 close 를 보내도 끊긴 구간이다
            except Exception as e:  # noqa: BLE001
                gap.disconnected(now_ms())
                self.reconnects += 1
                print(f"[ws{idx}] disconnected: {e!r}; retry in {backoff}s", flush=True)
                if self.reconnects % 5 == 0:
                    telegram(f"ws collector group{idx} reconnect #{self.reconnects}: {e!r}"[:300])
                await asyncio.sleep(backoff)
                backoff = min(backoff * 2, 60)

    async def flusher(self) -> None:
        n = 0
        while True:
            await asyncio.sleep(60)
            n += 1
            if n == 2 and self.counts["liq"] == 0:
                print("[warn] forceOrder 스트림 2분간 0건 — 바이낸스가 이 네트워크에 청산 스트림을 안 보내는 중", flush=True)
            if n % 60 == 0:
                print(f"[stat] liq={self.counts['liq']} reconnects={self.reconnects}", flush=True)
            for w in (self.liq, self.ob1m, self.ob1s, self.tr1m):
                try:
                    w.flush()
                except Exception as e:  # noqa: BLE001
                    print(f"[flush] {e!r}", flush=True)

    async def month_watch(self) -> None:
        """다음 달 1일 00:05 UTC 까지 자고, 유니버스를 다시 읽어 구독 교체 신호를 보낸다."""
        while True:
            now = datetime.now(timezone.utc)
            nxt = (now.replace(day=1, hour=0, minute=5, second=0, microsecond=0) + timedelta(days=32)).replace(day=1)
            await asyncio.sleep((nxt - now).total_seconds())
            try:
                from collectors.universe import current_top
                removed = self.refresh_symbols(current_top(50))
                print(f"[universe] resubscribe: removed={removed}", flush=True)
            except Exception as e:  # noqa: BLE001
                print(f"[universe] refresh failed: {e!r}", flush=True)
            self._resubscribe.set()

    async def main(self) -> None:
        record_startup_gap(now_ms())
        flusher = asyncio.create_task(self.flusher())
        watcher = asyncio.create_task(self.month_watch())
        telegram(f"ws collector start: {len(self.symbols)} symbols")
        try:
            while True:
                self._resubscribe.clear()
                groups = self.stream_groups()
                print(f"collector: {len(self.symbols)} symbols, {len(groups)} connections", flush=True)
                tasks = [asyncio.create_task(self.run_group(g, i)) for i, g in enumerate(groups)]
                await asyncio.gather(*tasks)  # 월초 교체 신호로 모두 끝나면 새 목록으로 다시 연결
        finally:
            flusher.cancel()
            watcher.cancel()
            for w in (self.liq, self.ob1m, self.ob1s, self.tr1m):
                w.close()
            telegram("ws collector stopped")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbols", help="쉼표 구분. 생략하면 universe.current_top(50)")
    ap.add_argument("--no-orderbook", action="store_true")
    a = ap.parse_args()
    if a.symbols:
        symbols = a.symbols.split(",")
    else:
        from collectors.universe import current_top
        symbols = current_top(50)
    asyncio.run(Collector(symbols, orderbook=not a.no_orderbook).main())


if __name__ == "__main__":
    main()
