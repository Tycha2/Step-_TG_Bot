import json
import requests
from settings import BASE_URL

def json_dumps(obj):
    return json.dumps(obj, ensure_ascii=False)

def send_message(chat_id, text, reply_markup=None):
    data = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
    }
    if reply_markup is not None:
        data["reply_markup"] = reply_markup

    requests.post(f"{BASE_URL}/sendMessage", json=data)

def send_keyboard(chat_id, text):
    keyboard = {
        "keyboard": [
            ["📊 Среднее за неделю"],
            ["📈 Среднее за месяц"],
            ["📉 Среднее за квартал"],
        ],
        "resize_keyboard": True,
    }
    send_message(chat_id, text, reply_markup=json_dumps(keyboard))
