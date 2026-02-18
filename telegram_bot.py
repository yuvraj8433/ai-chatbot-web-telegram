import os
import requests
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
API_URL = "https://web-production-079c.up.railway.app/api/chat"

print("BOT TOKEN LOADED:", BOT_TOKEN is not None)
print("API URL:", API_URL)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    user_id = str(update.effective_user.id)

    print("Message received from Telegram:", user_text)

    try:
        res = requests.post(API_URL, json={
            "message": user_text,
            "user_id": user_id
        })

        print("API STATUS:", res.status_code)
        print("API RESPONSE:", res.text)

        reply = res.json()["reply"]

    except Exception as e:
        print("ERROR:", e)
        reply = "Server se connect nahi ho pa raha 😢"

    await update.message.reply_text(reply, parse_mode="HTML")

print("🤖 Telegram bot starting...")
app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(MessageHandler(filters.TEXT, handle_message))

app.run_polling()
