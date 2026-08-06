import json

def load_json(path) -> dict:
    try:
        with open(path, "r", encoding="UTF-8") as f:
            data = json.load(f)
            return data
    except (FileNotFoundError, json.JSONDecodeError):
        data = {}
        return data
    
def dump_json(path, data: dict):
    with open(path, "w", encoding="UTF-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

