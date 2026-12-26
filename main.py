import requests
import time
import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running")
    def log_message(self, *args):
        pass

def run_server():
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()

threading.Thread(target=run_server, daemon=True).start()

COINS = {
    "BTC": "BTCUSDT",
    "ETH": "ETHUSDT",
    "SOL": "SOLUSDT"
}

def get_prices(coin):
    url = "https://data-api.binance.vision/api/v3/klines"
    try:
        response = requests.get(url, params={"symbol": COINS[coin], "interval": "5m", "limit": 288}, timeout=30)
        response.raise_for_status()
        data = response.json()
        return [float(x[4]) for x in data]
    except requests.RequestException as e:
        print("ERROR:", e, flush=True)
        return None

def calculate_ema(prices, period):
    multiplier = 2 / (period + 1)
    ema = prices[0]
    for price in prices[1:]:
        ema = price * multiplier + ema * (1 - multiplier)
    return ema

def calculate_rsi(prices):
    changes = [prices[i] - prices[i - 1] for i in range(1, len(prices))]
    gains = [max(x, 0) for x in changes]
    losses = [max(-x, 0) for x in changes]
    avg_gain = sum(gains[-14:]) / 14
    avg_loss = sum(losses[-14:]) / 14
    if avg_loss == 0:
        return 100
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

def analyse(coin):
    prices = get_prices(coin)
    if not prices or len(prices) < 30:
        print("Not enough data:", coin, flush=True)
        return
    ema12 = calculate_ema(prices, 12)
    ema26 = calculate_ema(prices, 26)
    rsi = calculate_rsi(prices)
    if ema12 > ema26 and rsi < 70:
        signal = "BUY BIAS"
    elif ema12 < ema26 and rsi > 30:
        signal = "SELL BIAS"
    else:
        signal = "WAIT"
    print("\n====================", flush=True)
    print("COIN:", coin, flush=True)
    print("PRICE: $", round(prices[-1], 4), flush=True)
    print("EMA 12:", round(ema12, 4), flush=True)
    print("EMA 26:", round(ema26, 4), flush=True)
    print("RSI:", round(rsi, 2), flush=True)
    print("SIGNAL:", signal, flush=True)
    print("====================", flush=True)

def main():
    while True:
        for coin in COINS:
            analyse(coin)
            time.sleep(5)
        print("Next analysis in 5 minutes", flush=True)
        time.sleep(300)

if __name__ == "__main__":
    main()
