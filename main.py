import os, threading, datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters

TOKEN = os.environ.get("BOT_TOKEN")
PORT = int(os.environ.get("PORT", 10000))
TZ = datetime.timezone(datetime.timedelta(hours=3))

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"Bot iko online")
    def log_message(self, *args): pass

def time_msg():
    n=datetime.datetime.now(TZ); day=n.strftime("%A"); h=n.hour
    d="🔴 BAD DAY, watu wengi" if day in ["Saturday","Sunday"] else "🟢 GOOD DAY kidogo" if day in ["Tuesday","Wednesday","Thursday"] else "🟡 Siku ya kawaida"
    hr="🟢 GOOD HOUR" if 2<=h<=5 else "🔴 BAD HOUR" if 19<=h<=23 else "🟡 HOUR ya kawaida"
    return f"📅 {day}: {d}\n⏰ {n.strftime('%H:%M')}: {hr}"

def analyse(r):
    candles=[]
    for i in range(0,len(r),5):
        c=r[i:i+5]
        if len(c)>=2: candles.append((c[0],max(c),min(c),c[-1]))
    o,h,l,close=candles[-1]; avg=sum(r[-10:])/min(10,len(r)); blue=sum(1 for x in r[-10:] if x<2)
    red=0
    for oo,hh,ll,cc in reversed(candles):
        if cc<oo: red+=1
        else: break
    if h-l>5: s="🟣 WARNING: MARKET UNPREDICTABLE\nInaruka sana. USIINGIE."
    elif r[-1]>=2 and r[-2]>=2: s=f"🟢 ALERT! X2 MARA MBILI MFULULIZO\n{r[-2]}x na {r[-1]}x. Bet ndogo, cashout 2.0x."
    elif red>=2 or blue>=7: s=f"🔴 WARNING: HALI MBAYA\nBlue {blue}/10. USIINGIE."
    elif avg>=2.5: s=f"🟢 HALI NZURI KIDOGO\nAverage {avg:.2f}x. Cashout 2.0x."
    else: s=f"🟡 HALI YA KAWAIDA\nAverage {avg:.2f}x. Cashout 1.8x."
    t="✈️ AVIATOR ANALYSIS\n\n"
    for i,(oo,hh,ll,cc) in enumerate(candles,1): t+=f"{'🟢' if cc>=oo else '🔴'} Candle {i}: O {oo}x H {hh}x L {ll}x C {cc}x\n"
    return f"{t}\n{s}\n\n{time_msg()}\n\n⚠️ Analysis tu, sio uhakika 100%."

async def start(update:Update, context:ContextTypes.DEFAULT_TYPE):
    kb=[[InlineKeyboardButton("✈️ ANALYSE AVIATOR",callback_data="a")],[InlineKeyboardButton("⏰ GOOD/BAD TIME",callback_data="t")],[InlineKeyboardButton("📚 NIFUNZE AVIATOR",callback_data="l")]]
    await update.message.reply_text("🔥 EUGENE AVIATOR BOT 24/7\n\nTuma rounds 10 za Betika:\n1.2 2.5 1.05 3.8 1.4 1.1 8.2 1.9 2.1 1.03",reply_markup=InlineKeyboardMarkup(kb))

async def btn(update:Update, context:ContextTypes.DEFAULT_TYPE):
    q=update.callback_query; await q.answer()
    if q.data=="a": await q.edit_message_text("✈️ Tuma rounds 10:\n1.2 2.5 1.05 3.8 1.4 1.1 8.2 1.9 2.1 1.03")
    elif q.data=="t": await q.edit_message_text(time_msg())
    else: await q.edit_message_text("📚 SOMO\nBlue nyingi = simama.\nX2 mara mbili = alert nzuri kidogo.\nPink moja haimaanishi next ni pink.\nUkipoteza mara 3, pumzika.")

async def handle(update:Update, context:ContextTypes.DEFAULT_TYPE):
    try:
        r=[float(x) for x in update.message.text.replace(","," ").split()]
        if len(r)>=5: await update.message.reply_text(analyse(r)); return
    except: pass
    await update.message.reply_text("Tuma rounds: 1.2 2.5 1.05 3.8 1.4 1.1 8.2 1.9 2.1 1.03")

threading.Thread(target=lambda: HTTPServer(("0.0.0.0",PORT),Handler).serve_forever(),daemon=True).start()
app=Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start",start))
app.add_handler(CallbackQueryHandler(btn))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND,handle))
app.run_polling()
