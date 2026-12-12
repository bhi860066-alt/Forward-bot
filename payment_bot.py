import telebot
from telebot import types
import qrcode
import io
import os
import time
import html
from datetime import datetime

# ================= CONFIG =================
BOT_TOKEN     = os.environ.get("BOT_TOKEN", "9174679279:AAG59qRtt6VgsiENYidIQtT-rfuVW1slEks")
CHANNEL_ID    = int(os.environ.get("CHANNEL_ID", "-1003758981914"))
UPI_ID        = os.environ.get("UPI_ID", "grouthindia@airtel")
UPI_NAME      = os.environ.get("UPI_NAME", "Corn bot")
WELCOME_IMAGE = "welcome.jpg"
ADMIN_IDS     = [8281475034]
# ==========================================

bot = telebot.TeleBot(BOT_TOKEN)
bot.timeout = 60
user_data = {}

PLANS = {
    "plan_49":   {"amount": 49,  "label": "🔥 Young Gril Indaian Mix Po*n 49₹ ( 40k+ Video )"},
    "plan_79":   {"amount": 79,  "label": "🥵 Virel Bhabhi Desi Po*n 79₹ (80k+ Video )"},
    "plan_99a":  {"amount": 99,  "label": "💋 Desi Gril Forest R#p 99₹ ( 40k+ Video )"},
    "plan_299":  {"amount": 299, "label": "🥵 Indian R#p Virel 299₹ ( 50k + Video )"},
    "plan_99b":  {"amount": 99,  "label": "🥵 Gay 99₹ ( 60k+ Video )"},
    "plan_129a": {"amount": 129, "label": "💕 Virel Instagram Star 129₹ (50k+ Video )"},
    "plan_149":  {"amount": 149, "label": "💋 Chield Po*n CP 149₹ ( 20k+ Video )"},
    "plan_129b": {"amount": 129, "label": "💕 Brother And Sister 129₹ (50k Video )"},
    "plan_99c":  {"amount": 99,  "label": "🥵 Russion Mall Virel 99₹ ( 30k+ Video )"},
    "plan_99d":  {"amount": 99,  "label": "💕 Desi Bhabhi Po*n 99₹ ( 50k+ Video )"},
}

def esc(text):
    return html.escape(str(text))

def generate_upi_qr(amount):
    upi_url = f"upi://pay?pa={UPI_ID}&pn={UPI_NAME}&am={amount}&cu=INR&tn=Payment"
    qr = qrcode.QRCode(box_size=10, border=4)
    qr.add_data(upi_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    bio = io.BytesIO()
    bio.name = "qr.png"
    img.save(bio, "PNG")
    bio.seek(0)
    return bio

def build_plan_keyboard():
    markup = types.InlineKeyboardMarkup(row_width=1)
    for k, p in PLANS.items():
        markup.add(types.InlineKeyboardButton(text=p["label"], callback_data=k))
    return markup

def send_welcome_screen(chat_id):
    caption = ("🙏 <b>स्वागत है!</b>\n\n"
               "नीचे दिए गए प्लान में से अपना प्लान चुनें।\n"
               "बल्क शे*क्सी* वीडियो का लाभ उठाए 🥵 ।")
    markup = build_plan_keyboard()
    if os.path.exists(WELCOME_IMAGE):
        with open(WELCOME_IMAGE, "rb") as photo:
            bot.send_photo(chat_id, photo, caption=caption,
                           parse_mode="HTML", reply_markup=markup)
    else:
        bot.send_message(chat_id, caption + "\n\n(⚠️ welcome.jpg नहीं मिली)",
                         parse_mode="HTML", reply_markup=markup)

@bot.message_handler(commands=['test'])
def test_channel(message):
    msg = bot.reply_to(message, "🔄 चैनल चेक हो रहा है...")
    result = []
    try:
        chat = bot.get_chat(CHANNEL_ID)
        result.append(f"✅ Channel मिला:\n   📛 Title: {esc(chat.title)}\n"
                      f"   🆔 ID: {chat.id}\n   📋 Type: {chat.type}")
    except Exception as e:
        result.append(f"❌ Channel ID गलत है\n   Error: {esc(e)}")
        bot.edit_message_text("🔍 <b>Test Result:</b>\n\n" + "\n\n".join(result),
                              chat_id=message.chat.id, message_id=msg.message_id,
                              parse_mode="HTML")
        return
    try:
        bot.send_message(CHANNEL_ID,
                         "🔔 <b>Bot Test</b> ✅\nचैनल कनेक्शन ठीक है!",
                         parse_mode="HTML")
        result.append("✅ Test message भेजा गया — चैनल देखें")
    except Exception as e:
        result.append(f"❌ Message नहीं भेजा:\n   {esc(e)}\n\n"
                      f"👉 बॉट को चैनल में Admin बनाएँ")
    bot.edit_message_text("🔍 <b>Test Result:</b>\n\n" + "\n\n".join(result),
                          chat_id=message.chat.id, message_id=msg.message_id,
                          parse_mode="HTML")

@bot.message_handler(commands=['start'])
def send_welcome(message):
    user_data.pop(message.from_user.id, None)
    send_welcome_screen(message.chat.id)

@bot.message_handler(commands=['cancel'])
def cancel(message):
    user_data.pop(message.from_user.id, None)
    bot.send_message(message.chat.id, "❌ रद्द कर दिया।\n/start से नया प्लान चुनें।")
    send_welcome_screen(message.chat.id)

@bot.callback_query_handler(func=lambda c: c.data in PLANS)
def handle_plan(call):
    uid  = call.from_user.id
    plan = PLANS[call.data]
    user_data[uid] = {"amount": plan["amount"], "plan_label": plan["label"],
                      "step": "waiting_payment"}
    bot.answer_callback_query(call.id, f"₹{plan['amount']} का QR तैयार है!")
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("✅ Payment हो गया", callback_data="payment_done"),
        types.InlineKeyboardButton("🔙 Back", callback_data="back_to_plans"),
    )
    bot.send_photo(call.message.chat.id, generate_upi_qr(plan["amount"]),
                   caption=(f"💰 <b>Plan:</b> {esc(plan['label'])}\n\n"
                            f"कृपया ₹{plan['amount']} का भुगतान करने के लिए QR Code स्कैन करें।\n\n"
                            f"🔹 UPI ID: <code>{UPI_ID}</code>\n\n"
                            f"भुगतान के बाद <b>Done</b> बटन दबाएँ।"),
                   parse_mode="HTML", reply_markup=markup)
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except Exception:
        pass

@bot.callback_query_handler(func=lambda c: c.data == "back_to_plans")
def back_to_plans(call):
    user_data.pop(call.from_user.id, None)
    bot.answer_callback_query(call.id, "🔙 प्लान बदलें")
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except Exception:
        pass
    send_welcome_screen(call.message.chat.id)

@bot.callback_query_handler(func=lambda c: c.data == "payment_done")
def ask_utr(call):
    uid = call.from_user.id
    if uid not in user_data:
        bot.answer_callback_query(call.id, "कृपया पहले प्लान चुनें।", show_alert=True)
        return
    user_data[uid]["step"] = "waiting_utr"
    bot.answer_callback_query(call.id)
    msg = bot.send_message(call.message.chat.id,
                           "📝 कृपया अपना <b>UTR / Transaction ID</b> भेजें।\n\n"
                           "(जैसे: 123456789012)\n\n"
                           "❌ रद्द करने के लिए /cancel भेजें।",
                           parse_mode="HTML")
    bot.register_next_step_handler(msg, process_utr)

def process_utr(message):
    uid = message.from_user.id
    if uid not in user_data:
        return
    if not message.text or len(message.text.strip()) < 3:
        m = bot.send_message(message.chat.id, "⚠️ कृपया सही UTR भेजें।")
        bot.register_next_step_handler(m, process_utr)
        return
    user_data[uid]["utr"]  = message.text.strip()
    user_data[uid]["step"] = "waiting_screenshot"
    msg = bot.send_message(message.chat.id,
                           "📸 अब कृपया <b>Payment का Screenshot</b> भेजें।\n\n"
                           "❌ रद्द करने के लिए /cancel भेजें।",
                           parse_mode="HTML")
    bot.register_next_step_handler(msg, process_screenshot)

def process_screenshot(message):
    uid = message.from_user.id
    if uid not in user_data:
        return
    file_id = None
    if message.photo:
        file_id = message.photo[-1].file_id
    elif message.document and message.document.mime_type and message.document.mime_type.startswith("image/"):
        file_id = message.document.file_id
    if not file_id:
        m = bot.send_message(message.chat.id, "⚠️ कृपया केवल फोटो (Screenshot) भेजें।")
        bot.register_next_step_handler(m, process_screenshot)
        return

    data = user_data[uid]
    data.update({
        "screenshot_id": file_id,
        "user_name":     message.from_user.full_name,
        "username":      message.from_user.username or "N/A",
        "user_id":       uid,
        "time":          datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
    })

    caption = (
        f"🔔 <b>नया Payment Request</b>\n\n"
        f"👤 <b>User:</b> {esc(data['user_name'])}\n"
        f"🆔 <b>User ID:</b> <code>{uid}</code>\n"
        f"📛 <b>Username:</b> @{esc(data['username'])}\n"
        f"💰 <b>Plan:</b> {esc(data['plan_label'])}\n"
        f"💵 <b>Amount:</b> ₹{data['amount']}\n"
        f"🧾 <b>UTR:</b> <code>{esc(data['utr'])}</code>\n"
        f"🕒 <b>Time:</b> {data['time']}"
    )

    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("✅ Approve", callback_data=f"approve_{uid}"),
        types.InlineKeyboardButton("❌ Reject",  callback_data=f"reject_{uid}"),
    )

    success = False
    last_err = None
    for attempt in range(3):
        try:
            bot.send_photo(CHANNEL_ID, data["screenshot_id"],
                           caption=caption, parse_mode="HTML",
                           reply_markup=markup, timeout=60)
            success = True
            break
        except Exception as e:
            last_err = e
            print(f"⚠️ Attempt {attempt+1} failed: {e}")
            time.sleep(2)

    if success:
        bot.send_message(message.chat.id,
                         "✅ आपका Payment Request भेज दिया गया है।\n"
                         "Admin द्वारा Verify होने के बाद बल्क वीडियो लिंक के थ्रो भेज दिया जाएगा। 🥵")
    else:
        bot.send_message(message.chat.id,
                         f"⚠️ Channel में भेजने में समस्या।\n\n"
                         f"<code>{esc(last_err)}</code>\n\n"
                         f"👉 Admin को बताएँ या /test भेजें।",
                         parse_mode="HTML")

@bot.callback_query_handler(func=lambda c: c.data.startswith(("approve_", "reject_")))
def handle_admin_action(call):
    if ADMIN_IDS and call.from_user.id not in ADMIN_IDS:
        bot.answer_callback_query(call.id, "❌ आप Admin नहीं हैं।", show_alert=True)
        return
    action, target_id = call.data.split("_")
    target_id = int(target_id)
    if target_id not in user_data:
        bot.answer_callback_query(call.id, "डेटा समाप्त हो चुका है।", show_alert=True)
        return
    data = user_data[target_id]

    if action == "approve":
        bot.answer_callback_query(call.id, "✅ Approved!")
        try:
            bot.send_message(target_id,
                             f"🎉 <b>Payment सफल!</b>\n\n"
                             f"आपका ₹{data['amount']} का प्लान एक्टिवेट हो गया है।\n"
                             f"धन्यवाद! 🙏",
                             parse_mode="HTML")
        except Exception:
            pass
        try:
            bot.edit_message_caption(
                caption=(f"✅ <b>APPROVED</b>\n\n"
                         f"👤 {esc(data['user_name'])}\n"
                         f"💰 ₹{data['amount']}\n"
                         f"🧾 <code>{esc(data['utr'])}</code>"),
                chat_id=CHANNEL_ID, message_id=call.message.message_id,
                parse_mode="HTML", reply_markup=None)
        except Exception:
            pass
    else:
        bot.answer_callback_query(call.id, "❌ Rejected!")
        try:
            bot.send_message(target_id,
                             "❌ <b>Payment Failed</b>\n\n"
                             "आपका Payment Verify नहीं हो सका।\n"
                             "कृपया सही UTR और Screenshot के साथ दोबारा प्रयास करें। /start",
                             parse_mode="HTML")
        except Exception:
            pass
        try:
            bot.edit_message_caption(
                caption=(f"❌ <b>REJECTED</b>\n\n"
                         f"👤 {esc(data['user_name'])}\n"
                         f"💰 ₹{data['amount']}\n"
                         f"🧾 <code>{esc(data['utr'])}</code>"),
                chat_id=CHANNEL_ID, message_id=call.message.message_id,
                parse_mode="HTML", reply_markup=None)
        except Exception:
            pass
    user_data.pop(target_id, None)

print("🤖 Bot चालू हो गया है...")
bot.infinity_polling(timeout=60, long_polling_timeout=60, skip_pending=True)
