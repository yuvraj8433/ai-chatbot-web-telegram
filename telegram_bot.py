import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes
import os
from dotenv import load_dotenv
load_dotenv()


BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
API_URL = "https://web-production-079c.up.railway.app/api/chat"

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    user_id = str(update.effective_user.id)  # ⭐ Telegram user id

    try:
        res = requests.post(API_URL, json={
            "message": user_text,
            "user_id": user_id
        })

        reply = res.json()["reply"]

    except Exception as e:
        reply = "Error connecting to AI server 😢"

    await update.message.reply_text(reply, parse_mode="HTML")

app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(MessageHandler(filters.TEXT, handle_message))

print("🤖 Telegram bot running...")
app.run_polling()
