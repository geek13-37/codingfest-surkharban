"""JSON records storage."""

import json
import os

from .paths import RECORDS_FILE


def load_records():
    if not os.path.exists(RECORDS_FILE):
        return {}
    try:
        with open(RECORDS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            if isinstance(data, dict):
                return {str(key): int(value) for key, value in data.items()}
    except (json.JSONDecodeError, OSError, ValueError):
        pass
    return {}


def save_record(player_name, score):
    """Пытается сохранить рекорд.
    Возвращает (это_новый_рекорд, текст_ошибки_или_None)."""
    try:
        records = load_records()
    except Exception as error:
        return False, f"не удалось прочитать рекорды: {error}"

    previous = records.get(player_name)
    is_best = previous is None or score > previous
    if not is_best:
        return False, None

    records[player_name] = score
    temp_path = RECORDS_FILE + ".tmp"
    try:
        with open(temp_path, "w", encoding="utf-8") as file:
            json.dump(records, file, ensure_ascii=False, indent=4)
        os.replace(temp_path, RECORDS_FILE)
        return True, None
    except OSError as error:
        try:
            if os.path.exists(temp_path):
                os.remove(temp_path)
        except OSError:
            pass
        try:
            with open(RECORDS_FILE, "w", encoding="utf-8") as file:
                json.dump(records, file, ensure_ascii=False, indent=4)
            return True, None
        except OSError as fallback_error:
            return True, f"не удалось сохранить рекорд: {fallback_error}"


def clear_all_records():
    try:
        if os.path.exists(RECORDS_FILE):
            os.remove(RECORDS_FILE)
    except OSError:
        pass


def get_best_score(player_name):
    return load_records().get(player_name, 0)


def sorted_records(sort_mode="name", name_filter=""):
    items = list(load_records().items())
    query = name_filter.strip().lower()
    if query:
        items = [(name, score) for name, score in items if query in name.lower()]
    if sort_mode == "score":
        items.sort(key=lambda item: (-item[1], item[0].lower()))
    else:
        items.sort(key=lambda item: item[0].lower())
    return items
