"""OKX 청산 WebSocket 상시 수집기 (키 불필요). 바이낸스 !forceOrder 는 이 네트워크에서 0건이라(11/17 실측) 보조 출처로 쓴다.

- liquidation-orders(SWAP) → raw/okx_liquidations/date=.parquet  (USDT 무기한만, 심볼은 바이낸스 표기 BTCUSDT 로 변환)
  qty 는 OKX 계약 수 × ctVal(계약당 코인 수) 로 코인 수량으로 환산, quote_qty = qty × 파산가격.
하루 파일 하나(UTC), 1분마다 그날 버퍼 전체 덮어쓰기(ws_collector.DailyWriter 재사용).

python -m collectors.okx_liquidations
"""
from __future__ import annotations

import asyncio
import json
import time

import requests
import websockets

from collectors.common import now_ms
from collectors.ws_collector import DailyWriter, GapTracker, day_of

WS = "wss://ws.okx.com:8443/ws/v5/public"
SUB = {"op": "subscribe", "args": [{"channel": "liquidation-orders", "instType": "SWAP"}]}


def parse_msg(msg: dict, ct_val: dict[str, float]) -> list[dict]:
    rows = []
    for inst in msg.get("data") or []:
        inst_id = inst.get("instId", "")
        if not inst_id.endswith("-USDT-SWAP"):
            continue
        symbol, cv = inst_id.replace("-USDT-SWAP", "USDT"), ct_val.get(inst_id, 1.0)
        for d in inst.get("details", []):
            price, qty = float(d["bkPx"]), float(d["sz"]) * cv
            rows.append({"ts": int(d["ts"]), "symbol": symbol, "side": d["side"].upper(), "pos_side": d["posSide"],
                         "price": price, "qty": qty, "quote_qty": price * qty})
    return rows


def fetch_ct_val() -> dict[str, float]:
    r = requests.get("https://www.okx.com/api/v5/public/instruments", params={"instType": "SWAP"}, timeout=30)
    r.raise_for_status()
    return {i["instId"]: float(i["ctVal"]) for i in r.json()["data"]}


async def main() -> None:
    ct_val = fetch_ct_val()
    writer = DailyWriter("okx_liquidations", lambda r: {"date": day_of(r["ts"])})
    gap, backoff, count, last_stat = GapTracker("okx_liquidations"), 1, 0, time.time()
    print(f"okx liquidations: {len(ct_val)} instruments", flush=True)
    while True:
        try:
            async with websockets.connect(WS, ping_interval=None, open_timeout=20) as ws:
                await ws.send(json.dumps(SUB))
                gap.reconnected(now_ms())
                backoff, last_ping = 1, time.time()
                while True:
                    try:
                        raw = await asyncio.wait_for(ws.recv(), timeout=25)
                    except asyncio.TimeoutError:
                        raw = None
                    if raw and raw != "pong":
                        for row in parse_msg(json.loads(raw), ct_val):
                            writer.add(row)
                            count += 1
                    if time.time() - last_ping > 20:  # OKX 는 30초 무통신이면 끊는다
                        await ws.send("ping")
                        last_ping = time.time()
                    if time.time() - writer._last_flush > 60:
                        writer.flush()
                    if time.time() - last_stat > 600:
                        print(f"[stat] liq={count}", flush=True)
                        last_stat = time.time()
        except Exception as e:  # noqa: BLE001 — 끊김은 기록하고 다시 붙는다
            gap.disconnected(now_ms())
            print(f"[okx] disconnected: {e!r}; retry in {backoff}s", flush=True)
            await asyncio.sleep(backoff)
            backoff = min(backoff * 2, 60)


if __name__ == "__main__":
    asyncio.run(main())
