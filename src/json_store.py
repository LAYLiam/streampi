import json
from pathlib import Path

FILENAME = Path("details.json")

def load_data() -> dict:
    """Loads whole json as a python dict,
       containing user details (i.e., action buttons and live channel handle).

    Returns:
        dict: representation of json.
    """
    if not FILENAME.exists():
        return {}
    with open(FILENAME, "r", encoding="utf-8") as file:
        return json.load(file)

def save_data(data: dict) -> None:
    """Dumps dict object into json file, overwrites existing content.

    Args:
        data (dict): dict to save into json file.
    """
    with open(FILENAME, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)

def get_field(field: str, default = None) -> any:
    """Gets the value of a field by key. 
       A default value can be set to accomodate empty values.

    Args:
        field (str): the key of the field.
        default (_type_, optional): value to use if the value is empty. Defaults to None.

    Returns:
        any: _description_
    """
    data = load_data()
    if field in data:
       return data.get(field)
    else:
       return default

def update_field(field: str, value: str | float | bool) -> None:
    """Updates a field by value.

    Args:
        field (str): the key of the field.
        value (str | float | bool): the value to save to the key/field.
    """
    data = load_data()
    data[field] = value
    save_data(data)