import json
import time
from datetime import datetime, timezone
import requests

BASE_URL = "https://data-api.binance.vision/api/v3"
TIMEFRAMES = ["1h", "4h", "1d"]
SHOW_RAW = True   # change to False to hide the raw JSON

def call_binance(path: str, params: dict):
    response = requests.get(f"{BASE_URL}/{path}", params=params, timeout=10)
    response.raise_for_status()
    data = response.json()
    if SHOW_RAW:
        print(f"\n--- RAW RESPONSE: {path} {params} ---")
        print(json.dumps(data, indent=2))
    return data

def get_last_closed_candle(symbol: str, interval: str) -> dict:
    """Get the close price of the most recent completed candle."""
    candles = call_binance("klines", {"symbol": symbol, "interval": interval, "limit": 2})
    now_ms = time.time() * 1000
    closed = [c for c in candles if c[6] < now_ms][-1]
    closed_at = datetime.fromtimestamp((closed[6] + 1) / 1000, tz=timezone.utc)
    return {
        "candle_close": float(closed[4]),
        "candle_closed_at": closed_at.strftime("%Y-%m-%d %H:%M UTC"),
    }

def get_binance_prices(symbols: str = "BTCUSDT,ETHUSDT") -> list[dict]:
    """Get current price, 1h/4h/1d stats and last candle close from Binance."""
    symbol_list = [s.strip().upper() for s in symbols.split(",")]
    results = {s: {"symbol": s} for s in symbol_list}

    for tf in TIMEFRAMES:
        tickers = call_binance("ticker", {
            "symbols": json.dumps(symbol_list, separators=(",", ":")),
            "windowSize": tf,
        })
        for c in tickers:
            coin = results[c["symbol"]]
            coin["current_price"] = float(c["lastPrice"])
            coin[tf] = {
                "open": float(c["openPrice"]),
                "high": float(c["highPrice"]),
                "low": float(c["lowPrice"]),
                "change_pct": float(c["priceChangePercent"]),
                "volume_usdt": float(c["quoteVolume"]),
                **get_last_closed_candle(c["symbol"], tf),
            }
    return list(results.values())

# This part runs the functions
coins = get_binance_prices("BTCUSDT")

print("\n=== FORMATTED RESULT ===")
for coin in coins:
    print(f"\n{coin['symbol']}  current price: {coin['current_price']:,.2f} USDT")
    for tf in TIMEFRAMES:
        t = coin[tf]
        print(f"  {tf}: {t['change_pct']:+.2f}% | high {t['high']:,.2f} | low {t['low']:,.2f} | candle close {t['candle_close']:,.2f} (at {t['candle_closed_at']})")