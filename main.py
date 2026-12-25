import json
import os
import threading
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

TOKEN = os.environ.get("BOT_TOKEN", "PASTE_YOUR_BOT_TOKEN_HERE")
DATA_FILE = "aviator_data.json"

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is live")
    def log_message(self, *args):
        pass

def run_server():
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()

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
        data.append({"multiplier": multiplier, "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")})
        save_data(data)
        await update.message.reply_text(f"✅ RESULT SAVED\n\nMultiplier: {multiplier:.2f}x")
    except ValueError:
        await update.message.reply_text("Enter a valid multiplier, e.g. /add 2.35")

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not data:
        await update.message.reply_text("No results recorded yet.")
        return
    values = [x["multiplier"] for x in data]
    await update.message.reply_text(
        "📊 AVIATOR STATISTICS\n\n"
        f"Total rounds: {len(values)}\n"
        f"Average: {sum(values)/len(values):.2f}x\n"
        f"Below 2x: {sum(x < 2 for x in values)}\n"
        f"2x to 9.99x: {sum(2 <= x < 10 for x in values)}\n"
        f"10x and above: {sum(x >= 10 for x in values)}\n"
        f"Highest: {max(values):.2f}x\n"
        f"Lowest: {min(values):.2f}x"
    )

async def history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not data:
        await update.message.reply_text("No history available.")
        return
    message = "📜 LAST 20 RESULTS\n\n"
    for item in reversed(data[-20:]):
        message += f"{item['multiplier']:.2f}x\n"
    await update.message.reply_text(message)

async def average(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not data:
        await update.message.reply_text("No data available.")
        return
    values = [x["multiplier"] for x in data]
    await update.message.reply_text(f"📈 Average multiplier: {sum(values)/len(values):.2f}x")

async def low(update: Update, context: ContextTypes.DEFAULT_TYPE):
    values = [x["multiplier"] for x in data]
    await update.message.reply_text(f"🔻 Results below 2.00x: {sum(x < 2 for x in values)}")

async def high(update: Update, context: ContextTypes.DEFAULT_TYPE):
    values = [x["multiplier"] for x in data]
    await update.message.reply_text(f"🚀 Results of 10.00x or higher: {sum(x >= 10 for x in values)}")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)

def main():
    threading.Thread(target=run_server, daemon=True).start()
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
