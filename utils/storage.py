import json

from utils.paths import HISTORY_FILE

def load_json():
    try:
        with open(HISTORY_FILE, "r", encoding="UTF-8") as f:
            data = json.load(f)
            return data
    except (FileNotFoundError, json.JSONDecodeError):
        data = {}
        return data
    
def dump_json(data: dict):
    with open(HISTORY_FILE, "w", encoding="UTF-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def save_json(name: str, seconds: int):
    data = load_json()

    if name in data:
        new_time = seconds + data[name]
        data[name] = new_time
    else:
        data[name] = seconds

    dump_json(data)