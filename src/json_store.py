import json
from pathlib import Path

FILENAME = Path("details.json")

def load_data() -> list[dict]:
    if not FILENAME.exists():
        return {}
    with open(FILENAME, "r", encoding="utf-8") as file:
        return json.load(file)

def save_data(data: list[dict]) -> None:
    with open(FILENAME, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)

def get_field(field: str, default = None) -> any:
    data = load_data()
    if field in data:
       return data.get(field)
    else:
       return default

def update_field(field: str, value: str | float | bool) -> None:
    data = load_data()
    data[field] = value
    save_data(data)