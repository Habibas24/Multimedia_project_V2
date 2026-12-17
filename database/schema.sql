PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS Users (
    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    name               TEXT    NOT NULL,
    age                INTEGER NOT NULL,
    gender             TEXT    NOT NULL CHECK (gender IN ('male', 'female')),
    height_cm          REAL    NOT NULL,
    weight_kg          REAL    NOT NULL,
    goal               TEXT    NOT NULL DEFAULT 'maintain'
                               CHECK (goal IN ('lose', 'maintain', 'gain')),
    activity_level     TEXT    NOT NULL DEFAULT 'moderate',
    daily_calorie_goal REAL,
    created_at         TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS Meals (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL REFERENCES Users(id) ON DELETE CASCADE,
    meal_type  TEXT    NOT NULL DEFAULT 'other',
    created_at TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS MealItems (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    meal_id    INTEGER NOT NULL REFERENCES Meals(id) ON DELETE CASCADE,
    name       TEXT    NOT NULL,
    quantity_g REAL    NOT NULL,
    calories   REAL    NOT NULL,
    protein    REAL    NOT NULL DEFAULT 0,
    carbs      REAL    NOT NULL DEFAULT 0,
    fat        REAL    NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_meals_user_date ON Meals(user_id, created_at);
CREATE INDEX IF NOT EXISTS idx_items_meal      ON MealItems(meal_id);
