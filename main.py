import requests
import pandas as pd
from datetime import datetime

COINS = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "SOL": "solana"
}

def analyse(coin):
    url = f"https://api.coingecko.com/api/v3/coins/{COINS[coin]}/market_chart"

    response = requests.get(
        url,
        params={"vs_currency": "usd", "days": "7"},
        timeout=20
    )
    response.raise_for_status()

    data = response.json()["prices"]
    df = pd.DataFrame(data, columns=["time", "price"])

    prices = df["price"]
    ema12 = prices.ewm(span=12).mean().iloc[-1]
    ema26 = prices.ewm(span=26).mean().iloc[-1]

    delta = prices.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()

    rs = gain / loss.replace(0, float("nan"))
    rsi = 100 - (100 / (1 + rs))
    current_rsi = rsi.iloc[-1]

    current_price = prices.iloc[-1]

    if pd.isna(current_rsi):
        signal = "HOLD"
    elif ema12 > ema26 and 50 < current_rsi < 70:
        signal = "BUY"
    elif ema12 < ema26 and 30 < current_rsi < 50:
        signal = "SELL"
    else:
        signal = "HOLD"

    print("\n========== CRYPTO AI PRO ==========")
    print("Coin:", coin)
    print("Price: $", round(current_price, 4))
    print("RSI:", round(current_rsi, 2))
    print("Signal:", signal)

    if signal == "BUY":
        print("Stop Loss:", round(current_price * 0.98, 4))
        print("Take Profit:", round(current_price * 1.04, 4))

    elif signal == "SELL":
        print("Stop Loss:", round(current_price * 1.02, 4))
        print("Take Profit:", round(current_price * 0.96, 4))

    print("Time:", datetime.now())
    print("===================================")


def main():
    while True:
        print("\n1. Bitcoin")
        print("2. Ethereum")
        print("3. Solana")
        print("4. Analyse all")
        print("5. Exit")

        choice = input("Choose option: ")

        try:
            if choice == "1":
                analyse("BTC")
            elif choice == "2":
                analyse("ETH")
            elif choice == "3":
                analyse("SOL")
            elif choice == "4":
                for coin in COINS:
                    analyse(coin)
            elif choice == "5":
                break
            else:
                print("Invalid option")

        except Exception as error:
            print("Error:", error)


if __name__ == "__main__":
    main()
