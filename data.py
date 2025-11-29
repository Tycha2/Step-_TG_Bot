import csv
from pathlib import Path
from datetime import datetime, timedelta
from settings import DATA_FILE

FIELDS = ["datetime", "chat_id", "steps"]


def init_csv():
    if not Path(DATA_FILE).exists():
        with open(DATA_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()


def add_steps(chat_id, steps: int):
    now = datetime.now()
    today = now.date().isoformat()

    rows = []
    updated = False

    if Path(DATA_FILE).exists():
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row["chat_id"] == str(chat_id) and row["datetime"].startswith(today):
                    row["datetime"] = now.isoformat()
                    row["steps"] = str(steps)
                    updated = True
                rows.append(row)

    if not updated:
        rows.append({
            "datetime": now.isoformat(),
            "chat_id": chat_id,
            "steps": steps
        })

    with open(DATA_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def get_steps_for_period(chat_id, days: int):
    end = datetime.now()
    start = end - timedelta(days=days)
    result = []

    if not Path(DATA_FILE).exists():
        return result

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["chat_id"] != str(chat_id):
                continue

            try:
                dt = datetime.fromisoformat(row["datetime"])
                if start <= dt <= end:
                    result.append(int(row["steps"]))
            except:
                pass

    return result
