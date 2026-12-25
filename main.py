import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is alive")

    def log_message(self, format, *args):
        pass

def run_server():
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()

threading.Thread(target=run_server, daemon=True).start()

import requests
import time
from datetime import datetime

COINS = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "SOL": "solana"
}

def ema(prices, period):
    k = 2 / (period + 1)
    value = sum(prices[:period]) / period
    for price in prices[period:]:
        value = price * k + value * (1 - k)
    return value

def rsi(prices, period=14):
    gains, losses = [], []
    for i in range(1, len(prices)):
        change = prices[i] - prices[i - 1]
        gains.append(max(change, 0))
        losses.append(max(-change, 0))

    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period

    for i in range(period, len(gains)):
        avg_gain = (avg_gain * (period - 1) + gains[i]) / period
        avg_loss = (avg_loss * (period - 1) + losses[i]) / period

    if avg_loss == 0:
        return 100 if avg_gain > 0 else 50
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

def analyse(coin):
    url = f"https://api.coingecko.com/api/v3/coins/{COINS[coin]}/market_chart"
    try:
        response = requests.get(
            url,
            params={"vs_currency": "usd", "days": "7"},
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=30
        )
        response.raise_for_status()
        prices = [item[1] for item in response.json()["prices"]]

        if len(prices) < 30:
            print(coin, "Not enough market data.", flush=True)
            return

        ema12 = ema(prices, 12)
        ema26 = ema(prices, 26)
        rsi_value = rsi(prices)
        current = prices[-1]

        if ema12 > ema26 and 50 < rsi_value < 70:
            signal = "BUY"
        elif ema12 < ema26 and 30 < rsi_value < 50:
            signal = "SELL"
        else:
            signal = "HOLD"

        print("\n==========================", flush=True)
        print("      CRYPTO AI PRO", flush=True)
        print("==========================", flush=True)
        print("COIN:", coin, flush=True)
        print("PRICE: $", round(current, 4), flush=True)
        print("RSI:", round(rsi_value, 2), flush=True)
        print("SIGNAL:", signal, flush=True)

        if signal == "BUY":
            print("STOP LOSS:", round(current * 0.98, 4), flush=True)
            print("TAKE PROFIT:", round(current * 1.04, 4), flush=True)
        elif signal == "SELL":
            print("STOP LOSS:", round(current * 1.02, 4), flush=True)
            print("TAKE PROFIT:", round(current * 0.96, 4), flush=True)

        print("TIME:", datetime.now(), flush=True)
        print("==========================", flush=True)

    except requests.exceptions.RequestException as error:
        print(coin, "Internet/API error:", error, flush=True)
    except (KeyError, IndexError, TypeError, ValueError) as error:
        print(coin, "Data error:", error, flush=True)

def main():
    while True:
        for coin in COINS:
            analyse(coin)
            time.sleep(5)
        print("\nWaiting 1 hour...", flush=True)
        time.sleep(3600)

if __name__ == "__main__":
    main()
