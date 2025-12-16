import asyncio
import json
import websockets
import time

BINANCE_WS = "wss://stream.binance.com:9443/ws"

async def stream_ticks(symbols, callback):
    streams = "/".join([f"{s.lower()}@trade" for s in symbols])
    url = f"{BINANCE_WS}/{streams}"

    async with websockets.connect(url) as ws:
        while True:
            msg = json.loads(await ws.recv())
            tick = {
                "timestamp": msg["T"],
                "symbol": msg["s"],
                "price": float(msg["p"]),
                "qty": float(msg["q"]),
                "recv_time": time.time()
            }
            callback(tick)
