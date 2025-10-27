import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from PIL import Image, ImageDraw, ImageFont
from datetime import datetime
import threading
from flask import Flask

# Flask app for Railway health check
web_app = Flask(__name__)

@web_app.route('/')
def home():
    return "🤖 Fake SS Generator Bot is Running!"

@web_app.route('/health')
def health():
    return {"status": "healthy", "service": "Fake SS Bot"}

# লগিং সেটআপ
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# বট টোকেন environment variable থেকে নিব
BOT_TOKEN = os.environ.get("BOT_TOKEN")

if not BOT_TOKEN:
    raise ValueError("Please set BOT_TOKEN environment variable")

# ইউজার সেশন স্টোরেজ
user_sessions = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    welcome_text = f"""
Hello 🍟️ {user.first_name or 'User'}
Smart SS Generator 🍟️ Is A Tool For Generating Financial Fake ScreenShot

+ Features:
◆ Smooth Experience
◆ Fast Loading & Responsive
◆ Easy-to-Use Interface

✔ Let's Get Started!
"""
    keyboard = [
        [InlineKeyboardButton("📌 Message 💀 🍟️ 🍟️ 🍟️", callback_data="message")],
        [
            InlineKeyboardButton("Bkash 🍟️", callback_data="bkash"),
            InlineKeyboardButton("Nagad 🍟️", callback_data="nagad")
        ],
        [InlineKeyboardButton("Binance 🍟️", callback_data="binance")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(welcome_text, reply_markup=reply_markup)

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    data = query.data
    
    if data in ["bkash", "nagad", "binance"]:
        user_sessions[user_id] = {"platform": data, "step": "waiting_details"}
        
        if data == "bkash":
            instructions = """
📱 *BKash Screenshot Generator*

Please send details in this format:

*Amount:* 1500
*Sender:* Rahim Ahmed
*Receiver:* Karim Khan  
*TXN:* A7B8C9D0E1
*Time:* 2024-01-15 14:30

💡 *Example:*
Amount: 1500
Sender: Rahim Ahmed
Receiver: Karim Khan
TXN: A7B8C9D0E1
Time: 2024-01-15 14:30
"""
        elif data == "nagad":
            instructions = """
📱 *Nagad Screenshot Generator*

Please send details in this format:

*Amount:* 2500
*Sender:* Salma Begum
*Receiver:* Fatima Akter
*TXN:* N123456789
*Time:* 2024-01-15 15:45

💡 *Example:*
Amount: 2500
Sender: Salma Begum
Receiver: Fatima Akter
TXN: N123456789
Time: 2024-01-15 15:45
"""
        else:  # binance
            instructions = """
💰 *Binance Screenshot Generator*

Please send details in this format:

*Amount:* 0.05 BTC
*Sender:* John Crypto
*Receiver:* Mike Trader
*TXN:* 0xa1b2c3d4e5f67890123456789abcdef
*Time:* 2024-01-15 16:20

💡 *Example:*
Amount: 0.05 BTC
Sender: John Crypto
Receiver: Mike Trader
TXN: 0xa1b2c3d4e5f67890123456789abcdef
Time: 2024-01-15 16:20
"""
        
        await query.edit_message_text(
            text=instructions,
            parse_mode='Markdown'
        )
    
    elif data == "message":
        await query.edit_message_text(
            text="📌 *Message Feature*\n\nThis feature will be available soon! 🍟️",
            parse_mode='Markdown'
        )

def parse_transaction_details(text):
    """টেক্সট থেকে ট্রানজেকশন ডিটেইলস পার্স করে"""
    details = {}
    lines = text.split('\n')
    
    for line in lines:
        if ':' in line:
            key, value = line.split(':', 1)
            key_clean = key.strip().lower().replace('*', '').replace('_', '')
            value_clean = value.strip()
            
            if 'amount' in key_clean:
                details['amount'] = value_clean
            elif 'sender' in key_clean or 'from' in key_clean:
                details['sender'] = value_clean
            elif 'receiver' in key_clean or 'to' in key_clean:
                details['receiver'] = value_clean
            elif 'txn' in key_clean or 'transaction' in key_clean or 'id' in key_clean:
                details['txn'] = value_clean
            elif 'time' in key_clean or 'date' in key_clean:
                details['time'] = value_clean
    
    return details

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    message_text = update.message.text
    
    if user_id in user_sessions and user_sessions[user_id].get("step") == "waiting_details":
        try:
            # প্রসেসিং মেসেজ সেন্ড করুন
            processing_msg = await update.message.reply_text("🔄 *Processing your request...*", parse_mode='Markdown')
            
            # ডিটেইলস পার্স করুন
            details = parse_transaction_details(message_text)
            platform = user_sessions[user_id]["platform"]
            
            # ডিফল্ট ভ্যালু সেট করুন
            details.setdefault('amount', '1,000')
            details.setdefault('sender', 'Unknown User')
            details.setdefault('receiver', 'Unknown Receiver')
            details.setdefault('txn', f"{platform.upper()}{datetime.now().strftime('%H%M%S')}")
            details.setdefault('time', datetime.now().strftime('%Y-%m-%d %H:%M'))
            
            # স্ক্রিনশট জেনারেট করুন
            image_path = generate_screenshot(platform, details)
            
            # প্রসেসিং মেসেজ ডিলিট করুন
            await context.bot.delete_message(chat_id=update.effective_chat.id, message_id=processing_msg.message_id)
            
            # ইমেজ সেন্ড করুন
            with open(image_path, 'rb') as photo:
                await update.message.reply_photo(
                    photo=photo,
                    caption=f"✅ *{platform.upper()} Screenshot Generated!* 🍟️\n\n"
                           f"📊 Amount: {details['amount']}\n"
                           f"👤 From: {details['sender']}\n"
                           f"👥 To: {details['receiver']}\n"
                           f"🆔 TXN: {details['txn']}",
                    parse_mode='Markdown'
                )
            
            # ফাইল ডিলিট করুন
            if os.path.exists(image_path):
                os.remove(image_path)
            
            # সেশন রিসেট করুন
            del user_sessions[user_id]
            
            # আবার অপশন শো করুন
            await show_main_options(update, context)
            
        except Exception as e:
            logger.error(f"Error: {e}")
            await update.message.reply_text(
                "❌ *Error generating screenshot!*\n\nPlease check your format and try again.",
                parse_mode='Markdown'
            )
    else:
        # যদি সেশন না থাকে, তাহলে মেইন মেনু শো করুন
        await show_main_options(update, context)

async def show_main_options(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📌 Message 💀 🍟️ 🍟️ 🍟️", callback_data="message")],
        [
            InlineKeyboardButton("Bkash 🍟️", callback_data="bkash"),
            InlineKeyboardButton("Nagad 🍟️", callback_data="nagad")
        ],
        [InlineKeyboardButton("Binance 🍟️", callback_data="binance")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if update.message:
        await update.message.reply_text("Choose Your Option:", reply_markup=reply_markup)
    else:
        await update.callback_query.message.reply_text("Choose Your Option:", reply_markup=reply_markup)

def generate_screenshot(platform, details):
    """প্ল্যাটফর্ম অনুযায়ী স্ক্রিনশট জেনারেট করে"""
    if platform == "bkash":
        return generate_bkash_screenshot(details)
    elif platform == "nagad":
        return generate_nagad_screenshot(details)
    elif platform == "binance":
        return generate_binance_screenshot(details)

def generate_bkash_screenshot(details):
    """বিকাশ স্টাইলের স্ক্রিনশট তৈরি করে"""
    width, height = 360, 640
    img = Image.new('RGB', (width, height), color='#FFFFFF')
    draw = ImageDraw.Draw(img)
    
    try:
        # Railway-এ ফন্ট ইস্যু এভয়েড করার জন্য
        from PIL import ImageFont
        try:
            font_large = ImageFont.truetype("arial.ttf", 24)
            font_medium = ImageFont.truetype("arial.ttf", 18)
            font_small = ImageFont.truetype("arial.ttf", 14)
        except:
            # Fallback fonts
            font_large = ImageFont.load_default()
            font_medium = ImageFont.load_default()
            font_small = ImageFont.load_default()
    except:
        from PIL import ImageFont
        font_large = ImageFont.load_default()
        font_medium = ImageFont.load_default()
        font_small = ImageFont.load_default()
    
    # হেডার সেকশন
    draw.rectangle([0, 0, width, 80], fill='#E2136E')
    draw.text((width//2, 40), "bKash", fill='white', font=font_large, anchor="mm")
    
    # স্ট্যাটাস বার
    draw.rectangle([0, 80, width, 120], fill='#F8F8F8')
    draw.text((20, 100), "Transaction Successful", fill='#00A650', font=font_medium)
    
    # কন্টেন্ট
    y_pos = 150
    draw.text((20, y_pos), f"Amount: ৳{details['amount']}", fill='black', font=font_medium)
    y_pos += 40
    draw.text((20, y_pos), f"From: {details['sender']}", fill='black', font=font_medium)
    y_pos += 40
    draw.text((20, y_pos), f"To: {details['receiver']}", fill='black', font=font_medium)
    y_pos += 40
    draw.text((20, y_pos), f"Transaction ID: {details['txn']}", fill='black', font=font_small)
    y_pos += 40
    draw.text((20, y_pos), f"Time: {details['time']}", fill='black', font=font_small)
    
    # ফুটার
    draw.rectangle([0, height-60, width, height], fill='#F8F8F8')
    draw.text((width//2, height-30), "bKash - A Better Life", fill='#E2136E', font=font_small, anchor="mm")
    
    filename = f"bkash_{details['txn']}.png"
    img.save(filename, quality=95)
    return filename

def generate_nagad_screenshot(details):
    """নগদ স্টাইলের স্ক্রিনশট তৈরি করে"""
    width, height = 360, 640
    img = Image.new('RGB', (width, height), color='#FFFFFF')
    draw = ImageDraw.Draw(img)
    
    try:
        from PIL import ImageFont
        try:
            font_large = ImageFont.truetype("arial.ttf", 24)
            font_medium = ImageFont.truetype("arial.ttf", 18)
            font_small = ImageFont.truetype("arial.ttf", 14)
        except:
            font_large = ImageFont.load_default()
            font_medium = ImageFont.load_default()
            font_small = ImageFont.load_default()
    except:
        from PIL import ImageFont
        font_large = ImageFont.load_default()
        font_medium = ImageFont.load_default()
        font_small = ImageFont.load_default()
    
    # হেডার
    draw.rectangle([0, 0, width, 80], fill='#E30B17')
    draw.text((width//2, 40), "Nagad", fill='white', font=font_large, anchor="mm")
    
    # স্ট্যাটাস
    draw.rectangle([0, 80, width, 120], fill='#FFF5F5')
    draw.text((20, 100), "Payment Successful", fill='#00A650', font=font_medium)
    
    # কন্টেন্ট
    y_pos = 150
    draw.text((20, y_pos), f"Paid Amount: ৳{details['amount']}", fill='black', font=font_medium)
    y_pos += 40
    draw.text((20, y_pos), f"From: {details['sender']}", fill='black', font=font_medium)
    y_pos += 40
    draw.text((20, y_pos), f"To: {details['receiver']}", fill='black', font=font_medium)
    y_pos += 40
    draw.text((20, y_pos), f"Transaction ID: {details['txn']}", fill='black', font=font_small)
    y_pos += 40
    draw.text((20, y_pos), f"Date & Time: {details['time']}", fill='black', font=font_small)
    
    # ফুটার
    draw.rectangle([0, height-60, width, height], fill='#FFF5F5')
    draw.text((width//2, height-30), "Nagad - Digital Financial Service", fill='#E30B17', font=font_small, anchor="mm")
    
    filename = f"nagad_{details['txn']}.png"
    img.save(filename, quality=95)
    return filename

def generate_binance_screenshot(details):
    """বাইন্যান্স স্টাইলের স্ক্রিনশট তৈরি করে"""
    width, height = 360, 640
    img = Image.new('RGB', (width, height), color='#0C0E12')
    draw = ImageDraw.Draw(img)
    
    try:
        from PIL import ImageFont
        try:
            font_large = ImageFont.truetype("arial.ttf", 22)
            font_medium = ImageFont.truetype("arial.ttf", 18)
            font_small = ImageFont.truetype("arial.ttf", 14)
        except:
            font_large = ImageFont.load_default()
            font_medium = ImageFont.load_default()
            font_small = ImageFont.load_default()
    except:
        from PIL import ImageFont
        font_large = ImageFont.load_default()
        font_medium = ImageFont.load_default()
        font_small = ImageFont.load_default()
    
    # হেডার
    draw.rectangle([0, 0, width, 70], fill='#1E2026')
    draw.text((width//2, 35), "Binance", fill='#F0B90B', font=font_large, anchor="mm")
    
    # স্ট্যাটাস
    draw.rectangle([20, 90, width-20, 130], fill='#2B2F36', outline='#F0B90B')
    draw.text((width//2, 110), "Withdrawal Successful", fill='#00A650', font=font_medium, anchor="mm")
    
    # কন্টেন্ট
    y_pos = 170
    draw.text((20, y_pos), f"Amount: {details['amount']}", fill='white', font=font_medium)
    y_pos += 40
    draw.text((20, y_pos), f"From: {details['sender']}", fill='white', font=font_medium)
    y_pos += 40
    draw.text((20, y_pos), f"To: {details['receiver']}", fill='white', font=font_medium)
    y_pos += 40
    draw.text((20, y_pos), f"TXID: {details['txn']}", fill='white', font=font_small)
    y_pos += 40
    draw.text((20, y_pos), f"Time: {details['time']}", fill='#888', font=font_small)
    
    # ফুটার
    draw.rectangle([0, height-50, width, height], fill='#1E2026')
    draw.text((width//2, height-25), "www.binance.com", fill='#F0B90B', font=font_small, anchor="mm")
    
    filename = f"binance_{details['txn']}.png"
    img.save(filename, quality=95)
    return filename

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.error(msg="Exception occurred:", exc_info=context.error)

def run_flask():
    """Flask app run করবে Railway-এর জন্য"""
    port = int(os.environ.get("PORT", 5000))
    web_app.run(host='0.0.0.0', port=port)

def main():
    # বট টোকেন চেক
    if not BOT_TOKEN:
        logger.error("❌ BOT_TOKEN environment variable is not set!")
        return

    # বট অ্যাপ্লিকেশন তৈরি
    application = Application.builder().token(BOT_TOKEN).build()
    
    # হ্যান্ডলার যোগ
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_handler))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.add_error_handler(error_handler)
    
    # Flask server আলাদা থ্রেডে চালু
    flask_thread = threading.Thread(target=run_flask, daemon=True)
    flask_thread.start()
    
    # বট শুরু (পোলিং মোডে)
    print("🚀 Fake SS Generator Bot is running on Railway...")
    print("📱 Bot is ready to receive messages!")
    application.run_polling()

if __name__ == '__main__':
    main()