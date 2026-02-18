import os
import json
import requests
from flask import Flask, render_template, request, jsonify, session
import uuid
import re
from dotenv import load_dotenv



# ====== KEYS ======
load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = "mistralai/mistral-7b-instruct"

# ====== MEMORY ======
MEMORY_FOLDER = "memory"
os.makedirs(MEMORY_FOLDER, exist_ok=True)

def format_reply(text):
    """Convert **bold** to HTML <b> tags"""
    # **text** ko <b>text</b> mein convert karo
    text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
    # *text* ko <i>text</i> mein convert karo (optional)
    text = re.sub(r'\*(.*?)\*', r'<i>\1</i>', text)
    return text

def get_memory_path(user_id):
    return f"{MEMORY_FOLDER}/{user_id}.json"

def load_memory(user_id):
    path = get_memory_path(user_id)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    # Updated system prompt
    return [{
        "role": "system",
        "content": "You are a helpful AI assistant. Respond clearly and concisely. Use minimal emojis (1-2 max). Avoid unnecessary pop culture references. Focus on giving accurate and useful information."
    }]
def save_memory(user_id, messages):
    with open(get_memory_path(user_id), "w", encoding="utf-8") as f:
        json.dump(messages, f, indent=2, ensure_ascii=False)

def chat_with_ai(user_id, user_text):
    messages = load_memory(user_id)
    messages.append({"role": "user", "content": user_text})

    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    data = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0.3,
        "max_tokens": 500
    }

    response = requests.post(url, headers=headers, json=data)
    result = response.json()
    ai_reply = result["choices"][0]["message"]["content"].strip()

    messages.append({"role": "assistant", "content": ai_reply})
    save_memory(user_id, messages)

    return ai_reply

# ====== FLASK APP ======
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")  # Session ke liye zaroori

@app.route("/")
def index():
    # Har user ko ek unique session ID assign karo agar nahi hai
    if 'user_id' not in session:
        session['user_id'] = str(uuid.uuid4())
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message")
    user_id = session.get('user_id')

    if not user_message:
        return jsonify({"error": "No message"}), 400

    reply = chat_with_ai(user_id, user_message)
    formatted_reply = format_reply(reply)  # <-- Yahan format karo
    return jsonify({"reply": formatted_reply})

# 🔥 TELEGRAM + API ROUTE (no session needed)
@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.get_json()
    user_message = data.get("message")
    user_id = data.get("user_id")  # Telegram yaha se bhejega

    if not user_message or not user_id:
        return jsonify({"error": "Missing data"}), 400

    reply = chat_with_ai(user_id, user_message)
    formatted_reply = format_reply(reply)

    return jsonify({"reply": formatted_reply})


if __name__ == "__main__":
    app.run(debug=True)