import json
import os
from datetime import datetime
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes
)

TOKEN = "9023544274:AAGCO7rfuaLsbHVC7gZ0HTKyHiDnRUy5utM"
DATA_FILE = "aviator_data.json"


def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return []


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)


data = load_data()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "✈️ AVIATOR STATISTICS BOT\n\n"
        "Commands:\n"
        "/add 2.35 - Add multiplier\n"
        "/stats - View statistics\n"
        "/history - Last 20 results\n"
        "/average - Average multiplier\n"
        "/low - Results below 2x\n"
        "/high - Results above 10x\n"
        "/help - Help"
    )


async def add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /add 2.35")
        return

    try:
        multiplier = float(context.args[0])

        if multiplier < 1:
            raise ValueError

        entry = {
            "multiplier": multiplier,
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        data.append(entry)
        save_data(data)

        await update.message.reply_text(
            f"✅ RESULT SAVED\n\n"
            f"Multiplier: {multiplier:.2f}x"
        )

    except ValueError:
        await update.message.reply_text(
            "Enter a valid multiplier, e.g. /add 2.35"
        )


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not data:
        await update.message.reply_text("No results recorded yet.")
        return

    values = [x["multiplier"] for x in data]

    average = sum(values) / len(values)
    low = sum(x < 2 for x in values)
    medium = sum(2 <= x < 10 for x in values)
    high = sum(x >= 10 for x in values)

    await update.message.reply_text(
        "📊 AVIATOR STATISTICS\n\n"
        f"Total rounds: {len(values)}\n"
        f"Average: {average:.2f}x\n"
        f"Below 2x: {low}\n"
        f"2x to 9.99x: {medium}\n"
        f"10x and above: {high}\n"
        f"Highest: {max(values):.2f}x\n"
        f"Lowest: {min(values):.2f}x"
    )


async def history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not data:
        await update.message.reply_text("No history available.")
        return

    recent = data[-20:]

    message = "📜 LAST 20 RESULTS\n\n"

    for item in reversed(recent):
        message += f"{item['multiplier']:.2f}x\n"

    await update.message.reply_text(message)


async def average(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not data:
        await update.message.reply_text("No data available.")
        return

    values = [x["multiplier"] for x in data]

    result = sum(values) / len(values)

    await update.message.reply_text(
        f"📈 Average multiplier: {result:.2f}x"
    )


async def low(update: Update, context: ContextTypes.DEFAULT_TYPE):
    values = [x["multiplier"] for x in data]
    count = sum(x < 2 for x in values)

    await update.message.reply_text(
        f"🔻 Results below 2.00x: {count}"
    )


async def high(update: Update, context: ContextTypes.DEFAULT_TYPE):
    values = [x["multiplier"] for x in data]
    count = sum(x >= 10 for x in values)

    await update.message.reply_text(
        f"🚀 Results of 10.00x or higher: {count}"
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)


def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("add", add))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("history", history))
    app.add_handler(CommandHandler("average", average))
    app.add_handler(CommandHandler("low", low))
    app.add_handler(CommandHandler("high", high))
    app.add_handler(CommandHandler("help", help_command))

    print("Aviator Statistics Bot is running!")

    app.run_polling()


if __name__ == "__main__":
    main()
