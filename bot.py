import os
import requests
from flask import Flask, request
from openai import OpenAI

app = Flask(__name__)

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
OPENAI_API_KEY = os.environ["OPENAI_API_KEY"]

client = OpenAI(api_key=OPENAI_API_KEY)

TELEGRAM_API = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"


def send_message(chat_id, text):
    requests.post(
        f"{TELEGRAM_API}/sendMessage",
        json={
            "chat_id": chat_id,
            "text": text
        },
        timeout=30
    )


def ask_ai(question):
    response = client.responses.create(
        model="gpt-5-mini",
        instructions=(
            "أنت مساعد تعليمي لطالب في المرحلة الثانوية. "
            "اشرح الحل خطوة بخطوة وبطريقة بسيطة باللغة العربية المصرية. "
            "لا تساعد على تجاوز أقفال المنصات أو إرسال الإجابات تلقائياً."
        ),
        input=question
    )
    return response.output_text


@app.route("/", methods=["GET"])
def home():
    return "Qureo Bot is running."


@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True) or {}

    message = data.get("message", {})
    chat = message.get("chat", {})
    chat_id = chat.get("id")
    text = message.get("text")

    if chat_id and text:
        try:
            answer = ask_ai(text)
            send_message(chat_id, answer)
        except Exception as e:
            send_message(chat_id, "حصل خطأ أثناء معالجة السؤال. حاول مرة تانية.")

    return "OK"


def set_webhook():
    base_url = os.environ.get("RENDER_EXTERNAL_URL")

    if base_url:
        webhook_url = f"{base_url}/webhook"

        requests.post(
            f"{TELEGRAM_API}/setWebhook",
            json={"url": webhook_url},
            timeout=30
        )


if __name__ == "__main__":
    set_webhook()

    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
