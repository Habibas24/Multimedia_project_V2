# Data & Nutrition Analysis (Member 1)

## Setup
Run all commands from the project root folder (`NutriTrack-AI`).
```
pip install pandas requests python-dotenv
```

## Test
```
python services/nutrition_service.py
python services/calorie_calculator.py
```

## Rebuild the database (optional)
The CSV is already included. To rebuild it, copy `.env.example` to `.env`,
add your USDA API key, then run:
```
python build_food_database.py
```

## Nutrition
```python
from services.nutrition_service import get_food_nutrition

get_food_nutrition("rice", 150)
# {'name': 'rice', 'quantity_g': 150, 'calories': 195.0, 'protein': 3.6, 'carbs': 42.9, 'fat': 0.3}
```
- Returns `None` if the food is not found.
- Raises `ValueError` if the quantity is 0 or less.
- Needs `data/food_database.csv` and `ai/audio/food_aliases.json`.

## Calories (Mifflin-St Jeor)
```python
from services.calorie_calculator import (
    calculate_bmr, calculate_tdee, calculate_daily_goal, calculate_daily_calories
)

bmr = calculate_bmr(70, 170, 25, "female")    # 1476.5
tdee = calculate_tdee(bmr, "moderate")        # 2288.6
goal = calculate_daily_goal(tdee, "lose")     # 1788.6

# or all in one step
calculate_daily_calories(70, 170, 25, "female", "moderate", "lose")
# {'bmr': 1476.5, 'tdee': 2288.6, 'daily_goal': 1788.6}
```
- Inputs: weight in kg, height in cm, age in years
- gender: male, female
- activity_level: sedentary, light, moderate, active, very_active
- goal: lose, maintain, gain

## Notes
- Nutrition values come from USDA FoodData Central.
- Salads have no dressing, chocolate cake has no icing, hot dog has no bun.
- `food_aliases.json` is shared with the audio part.
