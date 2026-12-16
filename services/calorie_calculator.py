# Activity level multipliers (standard values)
ACTIVITY_FACTORS = {
    "sedentary": 1.2,         # little or no exercise
    "light": 1.375,           # light exercise 1-3 days/week
    "moderate": 1.55,         # moderate exercise 3-5 days/week
    "active": 1.725,          # hard exercise 6-7 days/week
    "very_active": 1.9,       # very hard exercise or physical job
}

# Calorie adjustment per goal
GOAL_ADJUSTMENTS = {
    "lose": -500,       # about 0.5 kg loss per week
    "maintain": 0,
    "gain": 300,        # gentle weight gain
}


def calculate_bmr(weight_kg, height_cm, age, gender):
    """
    Basal Metabolic Rate using the Mifflin-St Jeor equation.
    gender: "male" or "female"
    """
    gender = gender.lower().strip()
    base = 10 * weight_kg + 6.25 * height_cm - 5 * age

    if gender == "male":
        return round(base + 5, 1)
    elif gender == "female":
        return round(base - 161, 1)
    else:
        raise ValueError("gender must be 'male' or 'female'")


def calculate_tdee(bmr, activity_level):
    """
    Total Daily Energy Expenditure = BMR x activity factor.
    """
    key = activity_level.lower().strip()
    if key not in ACTIVITY_FACTORS:
        raise ValueError(f"activity_level must be one of: {list(ACTIVITY_FACTORS)}")
    return round(bmr * ACTIVITY_FACTORS[key], 1)


def calculate_daily_goal(tdee, goal):
    """
    Daily calorie goal = TDEE adjusted for the user's goal.
    goal: "lose", "maintain", or "gain"
    """
    key = goal.lower().strip()
    if key not in GOAL_ADJUSTMENTS:
        raise ValueError(f"goal must be one of: {list(GOAL_ADJUSTMENTS)}")
    return round(tdee + GOAL_ADJUSTMENTS[key], 1)


def calculate_daily_calories(weight_kg, height_cm, age, gender, activity_level, goal):
    """
    Convenience function: runs all 3 steps and returns everything.
    """
    bmr = calculate_bmr(weight_kg, height_cm, age, gender)
    tdee = calculate_tdee(bmr, activity_level)
    daily_goal = calculate_daily_goal(tdee, goal)
    return {
        "bmr": bmr,
        "tdee": tdee,
        "daily_goal": daily_goal,
    }


if __name__ == "__main__":
    # Quick test: 70 kg, 170 cm, 25 years, female, moderate activity, lose weight
    print(calculate_daily_calories(70, 170, 25, "female", "moderate", "lose"))
