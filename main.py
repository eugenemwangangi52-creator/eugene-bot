import os, threading, datetime, hashlib, random, io
from http.server import BaseHTTPRequestHandler, HTTPServer
from PIL import Image, ImageDraw, ImageFont
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters

TOKEN=os.environ.get("BOT_TOKEN"); PORT=int(os.environ.get("PORT",10000))
TZ=datetime.timezone(datetime.timedelta(hours=3))
BG=(10,17,35); CARD=(22,32,55); GREEN=(34,197,94); RED=(239,68,68); WHITE=(255,255,255); GREY=(170,180,200); YELLOW=(250,204,21); BLUE=(56,189,248)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"Bot iko online")
    def log_message(self,*a): pass

def font(s,bold=True):
    p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    try: return ImageFont.truetype(p,s)
    except: return ImageFont.load_default()

def box(d,xy,fill=CARD):
    d.rounded_rectangle(xy,radius=28,fill=fill)

def aviator_image(r):
    candles=[]
    for i in range(0,len(r),5):
        c=r[i:i+5]
        if len(c)>=2: candles.append((c[0],max(c),min(c),c[-1]))
    avg=sum(r[-10:])/min(10,len(r)); blue=sum(1 for x in r[-10:] if x<2)
    green=sum(1 for o,h,l,c in candles if c>=o); red=len(candles)-green
    if r[-1]>=2 and r[-2]>=2: conf,pred,cash,signal=72,"2.00x - 3.50x","2.00x","INGIA BET NDOGO"
    elif blue>=7 or red>green: conf,pred,cash,signal=68,"1.00x - 1.60x","USIINGIE","WARNING: USIINGIE"
    elif avg>=2.5: conf,pred,cash,signal=65,"1.80x - 3.00x","2.00x","INGIA KWA MAKINI"
    else: conf,pred,cash,signal=58,"1.50x - 2.20x","1.80x","SUBIRI KIDOGO"
    img=Image.new("RGB",(1080,1500),BG); d=ImageDraw.Draw(img)
    d.text((50,40),"EUGENE PREDICTION BOT",font=font(42),fill=WHITE)
    d.text((50,100),"AVIATOR CANDLESTICK ANALYSIS",font=font(30),fill=BLUE)
    box(d,(40,160,1040,760))
    top=max(max(c[1] for c in candles),3); left,right,top_y,bot_y=130,990,210,690
    for i in range(6):
        y=bot_y-(bot_y-top_y)*i/5; val=1+(top-1)*i/5
        d.line([(left,y),(right,y)],fill=(45,58,85),width=2)
        d.text((45,y-16),f"{val:.1f}x",font=font(24,False),fill=GREY)
    step=(right-left)/max(len(candles),1)
    for i,(o,h,l,c) in enumerate(candles):
        x=left+step*i+step/2; col=GREEN if c>=o else RED
        def Y(v): return bot_y-(v-1)/(top-1)*(bot_y-top_y)
        d.line([(x,Y(h)),(x,Y(l))],fill=col,width=6)
        y1,y2=Y(max(o,c)),Y(min(o,c)); y2=max(y2,y1+14)
        d.rounded_rectangle((x-28,y1,x+28,y2),radius=8,fill=col)
        d.text((x-10,705),str(i+1),font=font(24),fill=GREY)
    box(d,(40,800,1040,1130))
    d.text((70,830),"PREDICTION YA NEXT ROUND",font=font(34),fill=YELLOW)
    lines=[f"Target: {pred}",f"Confidence: {conf}%",f"Cashout: {cash}",f"Signal: {signal}",f"Green: {green}   Red: {red}   Blue: {blue}/10",f"Average: {avg:.2f}x"]
    for i,t in enumerate(lines): d.text((70,895+i*40),t,font=font(30,False),fill=WHITE)
    box(d,(40,1170,1040,1430),fill=(70,35,20))
    d.text((70,1200),"WARNING",font=font(36),fill=YELLOW)
    d.text((70,1260),"Prediction tu, sio uhakika.",font=font(30,False),fill=WHITE)
    d.text((70,1310),"Aviator inaweza badilika ghafla.",font=font(30,False),fill=WHITE)
    d.text((70,1360),"Usitumie pesa ya muhimu.",font=font(30,False),fill=WHITE)
    out=io.BytesIO(); img.save(out,"PNG"); out.seek(0); return out

def football_image(text):
    parts=text.lower().split(" vs ") if " vs " in text.lower() else text.lower().split(" v ")
    home,away=[p.strip().title() for p in parts]
    seed=int(hashlib.md5((home+away+str(datetime.date.today())).encode()).hexdigest(),16); rnd=random.Random(seed)
    hg=rnd.choice([0,1,1,2,2,3]); ag=rnd.choice([0,1,1,2,2])
    winner=home if hg>ag else away if ag>hg else "Draw"
    img=Image.new("RGB",(1080,1250),BG); d=ImageDraw.Draw(img)
    d.text((50,40),"EUGENE PREDICTION BOT",font=font(42),fill=WHITE)
    d.text((50,100),"FOOTBALL PREDICTION",font=font(32),fill=GREEN)
    box(d,(40,170,1040,430))
    d.text((70,220),home,font=font(44),fill=WHITE); d.text((70,285),"vs",font=font(32),fill=YELLOW); d.text((70,340),away,font=font(44),fill=WHITE)
    box(d,(40,470,1040,950))
    lines=[f"Winner: {winner}",f"Correct Score: {hg} - {ag}",f"BTTS: {'GG' if hg>0 and ag>0 else 'No GG'}",f"Goals: {'Over 2.5' if hg+ag>=3 else 'Under 2.5'}",f"Corners: Over {rnd.choice([7.5,8.5,9.5])}",f"Confidence: {rnd.randint(55,78)}%"]
    for i,t in enumerate(lines): d.text((70,520+i*68),t,font=font(36,False),fill=WHITE)
    box(d,(40,990,1040,1180),fill=(70,35,20))
    d.text((70,1020),"WARNING",font=font(34),fill=YELLOW)
    d.text((70,1080),"Prediction tu, sio uhakika.",font=font(30,False),fill=WHITE)
    out=io.BytesIO(); img.save(out,"PNG"); out.seek(0); return out

async def start(update,context):
    kb=[[InlineKeyboardButton("AVIATOR PREDICT",callback_data="a")],[InlineKeyboardButton("FOOTBALL PREDICT",callback_data="f")]]
    await update.message.reply_text("EUGENE PREDICTION BOT\n\nAviator: tuma rounds 15\nFootball: Arsenal vs Chelsea",reply_markup=InlineKeyboardMarkup(kb))

async def btn(update,context):
    q=update.callback_query; await q.answer()
    await q.edit_message_text("Tuma rounds 15 za Aviator" if q.data=="a" else "Tuma: Arsenal vs Chelsea")

async def handle(update,context):
    text=update.message.text.strip()
    if " vs " in text.lower() or " v " in text.lower():
        await update.message.reply_photo(football_image(text),caption="Football Prediction"); return
    try:
        r=[float(x) for x in text.replace(","," ").split()]
        if len(r)>=10:
            await update.message.reply_photo(aviator_image(r),caption="Aviator Candlestick Prediction"); return
    except Exception as e:
        print(e); await update.message.reply_text(f"Error: {e}"); return
    await update.message.reply_text("Tuma rounds 15 za Aviator AU Arsenal vs Chelsea")

threading.Thread(target=lambda:HTTPServer(("0.0.0.0",PORT),Handler).serve_forever(),daemon=True).start()
app=Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start",start)); app.add_handler(CallbackQueryHandler(btn))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND,handle)); app.run_polling()
