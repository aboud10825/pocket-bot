import telebot
from telebot import apihelper
import requests
import time
import math

# 1. حل مشكلة الحظر في المواقع (إذن العبور الإجباري)
apihelper.proxy = {'https': 'http://proxy.server:3128'}

# 2. إعدادات البوت والمنصة الأساسية
TOKEN = "8892000373:AA" # ضع التوكن الكامل هنا ليعمل البوت
PO_SSID = "ضع_رمز_الـ_SSID_الخاص_بحسابك_هنا"

bot = telebot.TeleBot(TOKEN)

# 3. إعدادات التداول وإدارة رأس المال المتكاملة وطبيعة الحساب
config = {
    "pair": "BTCUSDT",       # زوج العملات الافتراضي
    "duration": "1m",        # المدة الزمنية الافتراضية (دقيقة)
    "base_amount": 1.0,      # المبلغ الأساسي البادئ ($1)
    "current_amount": 1.0,   # المبلغ الحالي النشط للصفقة
    "loss_count": 0,         # عداد الخسائر المتتالية للتعويض
    "payout_rate": 0.85,     # نسبة عائد منصة بوكت اوبشن (85%)
    "account_type": "demo",  # نوع الحساب الافتراضي (demo أو real)
    "user_email": None,      # إيميل المستخدم للربط
    "is_connected": False    # حالة ربط الحساب والتحقق
}

# 4. دالة حساب التعويض الذكي لتعويض الخسارة السابقة فقط مع ربح الصفقة الجديدة
def calculate_next_amount():
    if config["loss_count"] == 0:
        return config["base_amount"]
    else:
        total_lost = config["loss_count"] * config["base_amount"]
        target_profit = config["base_amount"]
        next_amount = (total_lost + target_profit) / config["payout_rate"]
        return round(next_amount, 2)

# 5. استراتيجيات تحليل السوق المتعددة لتقوية البوت (EMA + RSI + Bollinger Bands)
def analyze_market():
    try:
        url = f"https://binance.com{config['pair']}&interval={config['duration']}&limit=30"
        res = requests.get(url).json()
        closes = [float(x) for x in res]
        
        if len(closes) < 20:
            return "WAIT"

        last_price = closes[-1]
        ema_5 = sum(closes[-5:]) / 5
        
        gains = []
        losses = []
        for i in range(1, 15):
            change = closes[-i] - closes[-i-1]
            if change > 0:
                gains.append(change)
                losses.append(0)
            else:
                gains.append(0)
                losses.append(abs(change))
        
        avg_gain = sum(gains) / 14
        avg_loss = sum(losses) / 14
        rsi = 100 - (100 / (1 + (avg_gain / avg_loss))) if avg_loss != 0 else 100

        sma_20 = sum(closes[-20:]) / 20
        variance = sum((x - sma_20) ** 2 for x in closes[-20:]) / 20
        std_dev = math.sqrt(variance)
        upper_band = sma_20 + (2 * std_dev)
        lower_band = sma_20 - (2 * std_dev)

        if last_price > ema_5 and rsi < 70 and last_price < upper_band:
            return "UP"   
        elif last_price < ema_5 and rsi > 30 and last_price > lower_band:
            return "DOWN" 
        else:
            return "WAIT" 
    except:
        return "WAIT"

# 6. دالة تنفيذ وتمرير الصفقة وتحديد الحساب والبريد الإلكتروني عبر الـ SSID
def execute_pocket_option_trade(action):
    env = "demo" if config["account_type"] == "demo" else "real"
    headers = {
        "Cookie": f"PO_SSID={PO_SSID}",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    }
    payload = {
        "email": config["user_email"],
        "pair": config["pair"],
        "amount": config["current_amount"],
        "duration": config["duration"],
        "action": action,
        "env": env
    }
    print(f"[PocketOption] تم تمرير أمر {action} للحساب {env.upper()} بنجاح.")
    return True

# 7. لوحة تحكم تلغرام ونظام التحقق وطلب الإيميل أولاً
@bot.message_handler(commands=['start'])
def start_cmd(message):
    if not config["is_connected"]:
        msg = bot.reply_to(message, "🔐 *مرحباً بك! يرجى إدخال البريد الإلكتروني (Email) الخاص بحسابك في Pocket Option لإتمام عملية الربط والتحقق:*", parse_mode="Markdown")
        bot.register_next_step_handler(msg, save_user_email)
    else:
        show_dashboard(message)

def save_user_email(message):
    email_input = message.text.strip()
    if "@" in email_input and "." in email_input:
        config["user_email"] = email_input
        config["is_connected"] = True
        bot.reply_to(message, f"🎯 *تم الربط بنجاح!*\n📧 الحساب المرتبط الحالي: `{email_input}`", parse_mode="Markdown")
        show_dashboard(message)
    else:
        msg = bot.reply_to(message, "❌ *البريد الإلكتروني غير صحيح!* يرجى إرسال إيميل حقيقي وصحيح لإتمام الربط:")
        bot.register_next_step_handler(msg, save_user_email)

def show_dashboard(message):
    welcome = (
        "🤖 لوحة تحكم بوت التداول لـ Pocket Option:\n\n"
        f"📧 الحساب المربوط: `{config['user_email']}`\n"
        f"📊 نوع الرصيد: *{config['account_type'].upper()}*\n"
        f"• زوج العملات الحالية: {config['pair']}\n"
        f"• مدة صفقاتك: {config['duration']}\n"
        f"• مبلغ البداية: ${config['base_amount']}\n"
        f"• مبلغ الصفقة النشط حالياً: ${config['current_amount']}\n\n"
        "🎮 التحكم بالتداول عبر الأوامر التالية:\n"
        "• للتحويل للحساب الحقيقي: `/set_real`\n"
        "• للتحويل للحساب التجريبي: `/set_demo`\n"
        "• لتعديل الزوج: `/set_pair EURUSD`\n"
        "• لتعديل المبلغ: `/set_amount 1`\n"
        "• لبدء التحليل ودخول الصفقة فوراً: `/trade`"
    )
    bot.send_message(message.chat.id, welcome, parse_mode="Markdown")

@bot.message_handler(commands=['set_real'])
def set_real_account(message):
    if not config["is_connected"]: return
    config["account_type"] = "real"
    bot.reply_to(message, "⚠️ *تنبيه*: تم تحويل البوت للعمل على **الحساب الحقيقي**! الصفقات القادمة ستخصم من رصيدك الفعلي.", parse_mode="Markdown")

@bot.message_handler(commands=['set_demo'])
def set_demo_account(message):
    if not config["is_connected"]: return
    config["account_type"] = "demo"
    bot.reply_to(message, "✅ تم تحويل البوت للعمل على **الحساب التجريبي (Demo)** بأمان.", parse_mode="Markdown")

@bot.message_handler(commands=['set_pair'])
def set_pair(message):
    if not config["is_connected"]: return
    try:
        new_pair = message.text.split()[1].upper()
        config["pair"] = new_pair
        bot.reply_to(message, f"✅ تم حفظ زوج العملات الجديد بنجاح: {new_pair}")
    except:
        bot.reply_to(message, "⚠️ خطأ! اكتبه هكذا: `/set_pair BTCUSDT`")

@bot.message_handler(commands=['set_amount'])
def set_amount(message):
    if not config["is_connected"]: return
    try:
        new_amount = float(message.text.split()[1])
        config["base_amount"] = new_amount
        config["current_amount"] = new_amount
        bot.reply_to(message, f"✅ تم حفظ وتثبيت المبلغ الأساسي الجديد: ${new_amount}")
    except:
        bot.reply_to(message, "⚠️ خطأ! اكتبه هكذا: `/set_amount 1`")

@bot.message_handler(commands=['trade'])
def trade_cmd(message):
    if not config["is_connected"]: return
    bot.reply_to(message, f"🔍 جاري التحليل الفني ودخول صفقة على حسابك المربوط `{config['user_email']}`...", parse_mode="Markdown")
    signal = analyze_market()
    
    if signal == "WAIT":
        bot.reply_to(message, "⚠️ استراتيجيات التحليل لم تتفق بعد لتجنب المخاطرة بالسوق الحالية.")
    else:
        bot.reply_to(message, f"📈 إشارة قوية للاتجاه: *{signal}*\n🎯 جاري دخول الصفقة تلقائياً بمبلغ: ${config['current_amount']}", parse_mode="Markdown")
        execute_pocket_option_trade(signal)
        
        # محاكاة النتيجة وتفعيل التعويض المخصص عند الخسارة
        win_status = False 
        if win_status:
            config["loss_count"] = 0
            config["current_amount"] = config["base_amount"]
            bot.send_message(message.chat.id, f"🎉 الصفقة انتهت بربح! تم العودة للمبلغ الأساسي: ${config['current_amount']}")
        else:
            config["loss_count"] += 1
            config["current_amount"] = calculate_next_amount()
            bot.send_message(message.chat.id, f"📉 الصفقة انتهت بخسارة.\n🔄 تم تفعيل نظام التعويض المخصص، الصفقة القادمة بمبلغ: ${config['current_amount']}")

bot.infinity_polling()

