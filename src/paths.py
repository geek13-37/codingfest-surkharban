"""Filesystem paths and the records file location."""

import os
import sys


def _base_dir():
    if getattr(sys, "frozen", False):
        return getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


BASE_DIR = _base_dir()


def resource_path(*parts):
    return os.path.join(BASE_DIR, *parts)


def choose_records_file():
    candidates = []
    if getattr(sys, "frozen", False):
        candidates.append(os.path.dirname(sys.executable))
    else:
        candidates.append(BASE_DIR)
    candidates.append(os.path.join(os.path.expanduser("~"), ".surkharban"))
    for directory in candidates:
        try:
            os.makedirs(directory, exist_ok=True)
            test_path = os.path.join(directory, ".surkharban_write_test")
            with open(test_path, "w", encoding="utf-8") as test_file:
                test_file.write("ok")
            os.remove(test_path)
            return os.path.join(directory, "surkharban_records.json")
        except OSError:
            continue
    return "surkharban_records.json"


RECORDS_FILE = choose_records_file()
