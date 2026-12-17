"""Save / retrieve users and meals. Called by Member 3's backend routes."""
from datetime import date as _date

from .db import get_connection


# ---------- Users ----------
def create_user(name, age, gender, height_cm, weight_kg,
                goal="maintain", activity_level="moderate",
                daily_calorie_goal=None) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            """INSERT INTO Users (name, age, gender, height_cm, weight_kg,
                                  goal, activity_level, daily_calorie_goal)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (name, age, gender, height_cm, weight_kg,
             goal, activity_level, daily_calorie_goal),
        )
        return cur.lastrowid


def get_user(user_id):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM Users WHERE id = ?", (user_id,)).fetchone()
        return dict(row) if row else None


def update_calorie_goal(user_id, daily_calorie_goal) -> None:
    with get_connection() as conn:
        conn.execute("UPDATE Users SET daily_calorie_goal = ? WHERE id = ?",
                     (daily_calorie_goal, user_id))


# ---------- Meals ----------
def save_meal(user_id, foods, meal_type="other") -> int:
    """foods: list of dicts with name, quantity_g, calories, protein, carbs, fat.
    Returns the new meal id."""
    if not foods:
        raise ValueError("foods must not be empty")
    with get_connection() as conn:  # one transaction: all items or nothing
        cur = conn.execute(
            "INSERT INTO Meals (user_id, meal_type) VALUES (?, ?)",
            (user_id, meal_type),
        )
        meal_id = cur.lastrowid
        conn.executemany(
            """INSERT INTO MealItems (meal_id, name, quantity_g, calories,
                                      protein, carbs, fat)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            [(meal_id, f["name"], f["quantity_g"], f["calories"],
              f.get("protein", 0), f.get("carbs", 0), f.get("fat", 0))
             for f in foods],
        )
        return meal_id


def get_meal_history(user_id):
    """All meals of the user, newest first, each with its items and totals."""
    with get_connection() as conn:
        meals = conn.execute(
            "SELECT * FROM Meals WHERE user_id = ? ORDER BY created_at DESC, id DESC",
            (user_id,),
        ).fetchall()
        history = []
        for m in meals:
            items = [dict(r) for r in conn.execute(
                "SELECT name, quantity_g, calories, protein, carbs, fat "
                "FROM MealItems WHERE meal_id = ?", (m["id"],))]
            history.append({
                "meal_id": m["id"],
                "meal_type": m["meal_type"],
                "created_at": m["created_at"],
                "items": items,
                "total_calories": round(sum(i["calories"] for i in items), 1),
            })
        return history


def get_daily_summary(user_id, day=None):
    """Totals for one day (default: today) + goal, for the dashboard."""
    day = day or _date.today().isoformat()
    with get_connection() as conn:
        t = conn.execute(
            """SELECT COALESCE(SUM(mi.calories), 0) AS calories,
                      COALESCE(SUM(mi.protein),  0) AS protein,
                      COALESCE(SUM(mi.carbs),    0) AS carbs,
                      COALESCE(SUM(mi.fat),      0) AS fat,
                      COUNT(DISTINCT m.id)          AS meals_count
               FROM Meals m JOIN MealItems mi ON mi.meal_id = m.id
               WHERE m.user_id = ? AND date(m.created_at) = ?""",
            (user_id, day),
        ).fetchone()
        u = conn.execute("SELECT daily_calorie_goal FROM Users WHERE id = ?",
                         (user_id,)).fetchone()
    goal = u["daily_calorie_goal"] if u else None
    cal = round(t["calories"], 1)
    return {
        "date": day,
        "calories": cal,
        "protein": round(t["protein"], 1),
        "carbs": round(t["carbs"], 1),
        "fat": round(t["fat"], 1),
        "meals_count": t["meals_count"],
        "calorie_goal": goal,
        "remaining_calories": round(goal - cal, 1) if goal else None,
    }
