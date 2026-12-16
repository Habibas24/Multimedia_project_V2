import os
import time
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("USDA_API_KEY")

if not api_key:
    print("API key not found. Check your .env file.")
    raise SystemExit

# name used by the team -> USDA FDC ID
FOODS = {
    # basics
    "rice": 168880,
    "fried rice": 167668,
    "bread": 167532,
    "pasta": 2708357,
    "oatmeal": 2708380,
    "boiled potato": 170114,
    "lentils": 172421,
    "fava beans": 173753,

    # protein
    "omelette": 172185,
    "boiled egg": 173424,
    "grilled chicken": 171477,
    "chicken wings": 2706060,
    "steak": 2705824,
    "grilled salmon": 2706287,
    "tuna": 2706311,
    "falafel": 2707408,
    "hummus": 2707402,

    # dairy
    "milk": 2705385,
    "yogurt": 170886,
    "cheddar cheese": 2705709,

    # fruit and vegetables
    "apple": 171689,
    "banana": 173944,
    "orange": 2709171,
    "tomato": 2709719,
    "cucumber": 2709784,
    "caesar salad": 2709591,   # no dressing
    "greek salad": 2709830,    # no dressing

    # meals
    "pizza": 172041,
    "hamburger": 2706920,
    "hot dog": 2706166,
    "club sandwich": 2706993,
    "french fries": 2709458,
    "spaghetti bolognese": 167680,
    "lasagna": 2708750,
    "sushi": 2708959,

    # sweets
    "ice cream": 167575,
    "pancakes": 175009,
    "waffles": 2708325,
    "french toast": 2708335,
    "donuts": 2708062,
    "chocolate cake": 2707868,  # no icing
    "cheesecake": 2707861,
}

NUTRIENTS = {
    "Protein": "protein_per_100g",
    "Total lipid (fat)": "fat_per_100g",
    "Carbohydrate, by difference": "carbs_per_100g",
}

rows = []
problems = []

for name, fdc_id in FOODS.items():
    url = f"https://api.nal.usda.gov/fdc/v1/food/{fdc_id}"
    response = requests.get(url, params={"api_key": api_key}, timeout=30)

    if response.status_code != 200:
        print(f"FAILED: {name} (ID {fdc_id}) status {response.status_code}")
        problems.append(name)
        continue

    data = response.json()
    row = {
        "name": name,
        "fdc_id": fdc_id,
        "usda_description": data.get("description"),
        "calories_per_100g": None,
        "protein_per_100g": None,
        "carbs_per_100g": None,
        "fat_per_100g": None,
    }

    for n in data.get("foodNutrients", []):
        info = n.get("nutrient", {})
        nutrient_name = info.get("name") or ""
        unit = info.get("unitName")
        amount = n.get("amount")

        if nutrient_name == "Energy" and unit == "kcal":
            row["calories_per_100g"] = amount
        elif (nutrient_name.startswith("Energy (Atwater") and unit == "kcal"
              and row["calories_per_100g"] is None):
            row["calories_per_100g"] = amount
        elif nutrient_name in NUTRIENTS:
            row[NUTRIENTS[nutrient_name]] = amount

    if None in row.values():
        problems.append(name)

    rows.append(row)
    print(f"OK: {name} -> {row['calories_per_100g']} kcal")
    time.sleep(0.5)

os.makedirs("data", exist_ok=True)
df = pd.DataFrame(rows)
df.to_csv("data/food_database.csv", index=False)

print()
print(f"Saved {len(df)} foods to data/food_database.csv")
print(f"Problems: {problems if problems else 'none'}")
