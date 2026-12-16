import os
import json
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, "data", "food_database.csv")
ALIASES_PATH = os.path.join(BASE_DIR, "ai", "audio", "food_aliases.json")

_food_table = pd.read_csv(CSV_PATH)
_food_table["name"] = _food_table["name"].str.lower().str.strip()


def _load_aliases():
    """Load alternative names; return {} if the file is missing or broken."""
    try:
        with open(ALIASES_PATH, encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}
    return {
        alias.lower().strip(): name
        for name, aliases in data.items()
        for alias in aliases
    }


_alias_to_name = _load_aliases()


def normalize_name(food_name):
    """Turn names like 'French_Fries' or 'fries' into the database name."""
    key = " ".join(food_name.lower().replace("_", " ").split())
    return _alias_to_name.get(key, key)


def get_food_nutrition(food_name, quantity_grams):
    """
    Return calories and macros for a food and a quantity in grams.
    Returns None if the food is not found or its data is incomplete.
    """
    if quantity_grams <= 0:
        raise ValueError("quantity_grams must be positive")

    key = normalize_name(food_name)
    match = _food_table[_food_table["name"] == key]
    if match.empty:
        return None

    row = match.iloc[0]
    result = {"name": key, "quantity_g": quantity_grams}
    for field in ["calories", "protein", "carbs", "fat"]:
        value = row[f"{field}_per_100g"]
        if pd.isna(value):
            return None
        result[field] = round(float(value) * quantity_grams / 100, 1)
    return result


def list_foods():
    """Return the names of all foods in the database."""
    return _food_table["name"].tolist()


if __name__ == "__main__":
    print(get_food_nutrition("rice", 150))
    print(get_food_nutrition("fries", 100))      # alias
    print(get_food_nutrition("hot_dog", 100))    # image model style
    print(get_food_nutrition("unicorn", 100))    # not found -> None
