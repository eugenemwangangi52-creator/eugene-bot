import requests
import time
from datetime import datetime

COINS = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "SOL": "solana"
}

def analyse(coin):
    url = f"https://api.coingecko.com/api/v3/coins/{COINS[coin]}/market_chart"

    try:
        response = requests.get(
            url,
            params={"vs_currency": "usd", "days": "7"},
            timeout=30
        )

        response.raise_for_status()
        prices = [item[1] for item in response.json()["prices"]]

        if len(prices) < 30:
            print("Not enough market data.")
            return

        ema12 = sum(prices[-12:]) / 12
        ema26 = sum(prices[-26:]) / 26

        changes = [
            prices[i] - prices[i - 1]
            for i in range(1, len(prices))
        ]

        gains = [max(x, 0) for x in changes[-14:]]
        losses = [max(-x, 0) for x in changes[-14:]]

        avg_gain = sum(gains) / 14
        avg_loss = sum(losses) / 14

        if avg_loss == 0:
            rsi = 100 if avg_gain > 0 else 50
        else:
            rs = avg_gain / avg_loss
            rsi = 100 - (100 / (1 + rs))

        current = prices[-1]

        if ema12 > ema26 and 50 < rsi < 70:
            signal = "BUY"
        elif ema12 < ema26 and 30 < rsi < 50:
            signal = "SELL"
        else:
            signal = "HOLD"

        print("\n==========================")
        print("      CRYPTO AI PRO")
        print("==========================")
        print("COIN:", coin)
        print("PRICE: $", round(current, 4))
        print("RSI:", round(rsi, 2))
        print("SIGNAL:", signal)

        if signal == "BUY":
            print("STOP LOSS:", round(current * 0.98, 4))
            print("TAKE PROFIT:", round(current * 1.04, 4))

        elif signal == "SELL":
            print("STOP LOSS:", round(current * 1.02, 4))
            print("TAKE PROFIT:", round(current * 0.96, 4))

        print("TIME:", datetime.now())
        print("==========================")

    except requests.exceptions.RequestException as error:
        print("Internet/API error:", error)

    except (KeyError, IndexError, TypeError, ValueError) as error:
        print("Data error:", error)


def main():
    while True:
        print("\nCRYPTO AI PRO")
        print("1. Bitcoin")
        print("2. Ethereum")
        print("3. Solana")
        print("4. Analyse all")
        print("5. Exit")

        choice = input("Choose option: ").strip()

        if choice == "1":
            analyse("BTC")
        elif choice == "2":
            analyse("ETH")
        elif choice == "3":
            analyse("SOL")
        elif choice == "4":
            for coin in COINS:
                analyse(coin)
                time.sleep(2)
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Invalid option. Try again.")


if __name__ == "__main__":
    main()
