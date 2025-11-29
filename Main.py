import time
import threading
import schedule
import requests
from datetime import datetime

from settings import BASE_URL, REMINDER_TIME
from utils import send_message, send_keyboard
from data import init_csv, add_steps, get_steps_for_period


def average(values):
    return sum(values) / len(values) if values else 0


def handle_start(chat_id):
    text = (
        "Привет! 👋\n\n"
        "Отправь мне количество шагов за сегодня (только число).\n\n"
        "Кнопки ниже помогут посмотреть среднее:\n"
        "• за неделю\n"
        "• за месяц\n"
        "• за квартал"
    )
    send_keyboard(chat_id, text)


def handle_stats(chat_id, days, title):
    data = get_steps_for_period(chat_id, days)
    if not data:
        send_message(chat_id, f"❌ Нет данных за {title.lower()}.")
        return

    avg = average(data)
    total = sum(data)
    count = len(data)

    text = (
        f"📊 <b>Статистика за {title}</b>\n\n"
        f"Дней: <b>{count}</b>\n"
        f"Всего шагов: <b>{total}</b>\n"
        f"Среднее: <b>{avg:.0f}</b>"
    )
    send_message(chat_id, text)


def handle_steps_input(chat_id, text):
    try:
        steps = int(text)
        if steps < 0:
            raise ValueError
    except ValueError:
        send_message(chat_id, "⚠️ Отправь только число. Например: 8000")
        return

    add_steps(chat_id, steps)
    send_message(chat_id, f"✅ Записано {steps} шагов ({datetime.now():%d.%m.%Y})")


def handle_text(chat_id, text):
    match text:
        case "/start":
            handle_start(chat_id)
        case "📊 Среднее за неделю":
            handle_stats(chat_id, 7, "неделю (7 дней)")
        case "📈 Среднее за месяц":
            handle_stats(chat_id, 30, "месяц (30 дней)")
        case "📉 Среднее за квартал":
            handle_stats(chat_id, 90, "квартал (90 дней)")
        case _:
            handle_steps_input(chat_id, text)


def send_reminder():
    from data import Path, DATA_FILE, csv

    if not Path(DATA_FILE).exists():
        return

    users = set()
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            users.add(row["chat_id"])

    for uid in users:
        send_message(uid, "🔔 Не забудьте отправить свои шаги за сегодня!")


def schedule_worker():
    schedule.every().day.at(REMINDER_TIME).do(send_reminder)
    while True:
        schedule.run_pending()
        time.sleep(20)


def get_updates(offset=None):
    params = {"timeout": 30}
    if offset:
        params["offset"] = offset

    try:
        r = requests.get(f"{BASE_URL}/getUpdates", params=params)
        return r.json().get("result", [])
    except:
        return []


def main():
    init_csv()

    threading.Thread(target=schedule_worker, daemon=True).start()
    print("Бот запущен...")

    last = None

    while True:
        updates = get_updates(last)
        for upd in updates:
            last = upd["update_id"] + 1
            msg = upd.get("message")

            if not msg or "text" not in msg:
                continue

            handle_text(msg["chat"]["id"], msg["text"])

        time.sleep(1)


if __name__ == "__main__":
    main()
