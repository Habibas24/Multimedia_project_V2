# Multimedia_project_V2
# Data & Nutrition Analysis 

## Setup
```
pip install pandas requests python-dotenv
```
The CSV is already included, so the API key is only needed to rebuild it:
copy `.env.example` to `.env`, add your USDA key, then run `python build_food_database.py`.

## Nutrition
```python
from services.nutrition_service import get_food_nutrition

get_food_nutrition("rice", 150)
# {'name': 'rice', 'quantity_g': 150, 'calories': 195.0, 'protein': 3.6, 'carbs': 42.9, 'fat': 0.3}
```
Returns `None` if the food is not found. Raises `ValueError` if quantity is 0 or less.

## Calories
```python
from services.calorie_calculator import calculate_daily_calories

calculate_daily_calories(70, 170, 25, "female", "moderate", "lose")
# {'bmr': 1476.5, 'tdee': 2288.6, 'daily_goal': 1788.6}
```
- gender: male, female
- activity_level: sedentary, light, moderate, active, very_active
- goal: lose, maintain, gain

## Notes
- Salads have no dressing, chocolate cake has no icing, hot dog has no bun.
- `ai/audio/food_aliases.json` is shared with the audio part.
