
"""Save / retrieve users and meals. Called by backend routes."""

from .db import get_connection


# ---------- Users ----------

def create_user(name, age, gender, height_cm, weight_kg,
                goal="maintain", activity_level="moderate",
                daily_calorie_goal=None):
    with get_connection() as conn:
        cur = conn.execute(
            """INSERT INTO Users (
                name, age, gender, height_cm, weight_kg,
                goal, activity_level, daily_calorie_goal
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                name, age, gender, height_cm, weight_kg,
                goal, activity_level, daily_calorie_goal
            ),
        )
        return cur.lastrowid


def get_user(user_id):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM Users WHERE id = ?",
            (user_id,)
        ).fetchone()

        return dict(row) if row else None


def update_calorie_goal(user_id, daily_calorie_goal):
    with get_connection() as conn:
        conn.execute(
            "UPDATE Users SET daily_calorie_goal = ? WHERE id = ?",
            (daily_calorie_goal, user_id)
        )


# ---------- Meals ----------

def save_meal(user_id, foods, meal_type="other"):
    """Save a meal and its food items in one transaction."""

    if not foods:
        raise ValueError("foods must not be empty")

    with get_connection() as conn:
        cur = conn.execute(
            """INSERT INTO Meals (user_id, meal_type)
               VALUES (?, ?)""",
            (user_id, meal_type)
        )

        meal_id = cur.lastrowid

        conn.executemany(
            """INSERT INTO MealItems (
                meal_id, name, quantity_g, calories,
                protein, carbs, fat
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            [
                (
                    meal_id,
                    food["name"],
                    food["quantity_g"],
                    food["calories"],
                    food.get("protein", 0),
                    food.get("carbs", 0),
                    food.get("fat", 0)
                )
                for food in foods
            ]
        )

        return meal_id


def get_meal_history(user_id):
    """Return all user meals, newest first."""

    with get_connection() as conn:
        meals = conn.execute(
            """SELECT * FROM Meals
               WHERE user_id = ?
               ORDER BY created_at DESC, id DESC""",
            (user_id,)
        ).fetchall()

        history = []

        for meal in meals:
            items = [
                dict(row)
                for row in conn.execute(
                    """SELECT name, quantity_g, calories,
                              protein, carbs, fat
                       FROM MealItems
                       WHERE meal_id = ?""",
                    (meal["id"],)
                )
            ]

            history.append({
                "meal_id": meal["id"],
                "meal_type": meal["meal_type"],
                "created_at": meal["created_at"],
                "items": items,
                "total_calories": round(
                    sum(item["calories"] for item in items), 1
                )
            })

        return history


def get_daily_summary(user_id, day=None):
    """Return daily nutrition totals and remaining calories."""

    with get_connection() as conn:

        # Use SQLite UTC date consistently with created_at.
        if day is None:
            day = conn.execute(
                "SELECT date('now')"
            ).fetchone()[0]

        totals = conn.execute(
            """SELECT
                   COALESCE(SUM(mi.calories), 0) AS calories,
                   COALESCE(SUM(mi.protein), 0) AS protein,
                   COALESCE(SUM(mi.carbs), 0) AS carbs,
                   COALESCE(SUM(mi.fat), 0) AS fat,
                   COUNT(DISTINCT m.id) AS meals_count
               FROM Meals m
               JOIN MealItems mi ON mi.meal_id = m.id
               WHERE m.user_id = ?
                 AND date(m.created_at) = ?""",
            (user_id, day)
        ).fetchone()

        user = conn.execute(
            """SELECT daily_calorie_goal
               FROM Users
               WHERE id = ?""",
            (user_id,)
        ).fetchone()

    goal = user["daily_calorie_goal"] if user else None
    calories = round(totals["calories"], 1)

    return {
        "date": day,
        "calories": calories,
        "protein": round(totals["protein"], 1),
        "carbs": round(totals["carbs"], 1),
        "fat": round(totals["fat"], 1),
        "meals_count": totals["meals_count"],
        "calorie_goal": goal,
        "remaining_calories": (
            round(goal - calories, 1)
            if goal is not None else None
        )
    }
