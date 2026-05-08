"""Daily pomodoro statistics stored in a local JSON file."""

import json
import os
from datetime import date

STATS_FILE = os.path.join(os.path.expanduser("~"), ".pomodoro_stats.json")


def _load():
    if not os.path.exists(STATS_FILE):
        return {}
    with open(STATS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save(data):
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def add_pomodoro():
    """Record one completed pomodoro for today."""
    today = str(date.today())
    data = _load()
    if today not in data:
        data[today] = {"pomodoros": 0, "work_minutes": 0}
    data[today]["pomodoros"] += 1
    data[today]["work_minutes"] += 25
    _save(data)


def get_today_count():
    """Return number of pomodoros completed today."""
    today = str(date.today())
    data = _load()
    return data.get(today, {}).get("pomodoros", 0)


def get_today_minutes():
    """Return total work minutes completed today."""
    today = str(date.today())
    data = _load()
    return data.get(today, {}).get("work_minutes", 0)
