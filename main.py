import requests
import time

COINS = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "SOL": "solana"
}


def get_prices(coin):
    url = f"https://api.coingecko.com/api/v3/coins/{COINS[coin]}/market_chart"

    try:
        response = requests.get(
            url,
            params={
                "vs_currency": "usd",
                "days": "1"
            },
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        return [x[1] for x in data["prices"]]

    except requests.RequestException as e:
        print("ERROR:", e)
        return None


def calculate_ema(prices, period):
    multiplier = 2 / (period + 1)
    ema = prices[0]

    for price in prices[1:]:
        ema = price * multiplier + ema * (1 - multiplier)

    return ema


def calculate_rsi(prices):
    changes = [
        prices[i] - prices[i - 1]
        for i in range(1, len(prices))
    ]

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
        print("Not enough data:", coin)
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

    print("\n====================")
    print("COIN:", coin)
    print("PRICE: $", round(prices[-1], 4))
    print("EMA 12:", round(ema12, 4))
    print("EMA 26:", round(ema26, 4))
    print("RSI:", round(rsi, 2))
    print("SIGNAL:", signal)
    print("====================")


def main():
    while True:
        for coin in COINS:
            analyse(coin)
            time.sleep(5)

        print("Next analysis in 5 minutes")
        time.sleep(300)


if __name__ == "__main__":
    main()
