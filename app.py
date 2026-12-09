
import os
import hmac
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

TOKEN = os.environ.get("MAX_BOT_TOKEN")
WEBHOOK_SECRET = os.environ.get("WEBHOOK_SECRET")
CHANNEL_ID = -77448414350790

WELCOME_TEXT = """Добро пожаловать в канал «Турфирма Акти»! ✈️🌍

Рады, что вы присоединились к нам!

Здесь вас ждут выгодные предложения, горящие туры, интересные направления и идеи для вашего идеального отдыха.

Мечтаете о море, новых впечатлениях или незабываемом путешествии? Будем рады помочь воплотить мечту в реальность! ❤️

Турфирма «Акти» — работаем с 2008 года."""

@app.route("/", methods=["GET"])
def home():
    return "MAX Birthday Bot is running!"

@app.route("/webhook", methods=["POST"])
def webhook():
    received_secret = request.headers.get(
        "X-Max-Bot-Api-Secret", ""
    )

    if not WEBHOOK_SECRET or not hmac.compare_digest(
        received_secret, WEBHOOK_SECRET
    ):
        return jsonify({"error": "Unauthorized"}), 401

    data = request.get_json(silent=True) or {}

    if data.get("update_type") == "user_added":
        if data.get("chat_id") != CHANNEL_ID:
            return jsonify({"ok": True})

        if data.get("is_channel") is not True:
            return jsonify({"ok": True})

        user = data.get("user") or {}
        if user.get("is_bot"):
            return jsonify({"ok": True})

        if not TOKEN:
            return jsonify({"error": "Bot token is missing"}), 500

        response = requests.post(
            "https://platform-api2.max.ru/messages",
            headers={"Authorization": TOKEN},
            params={"chat_id": CHANNEL_ID},
            json={"text": WELCOME_TEXT},
            timeout=20
        )

        if not response.ok:
            return jsonify({"error": "MAX API error"}), 500

    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
