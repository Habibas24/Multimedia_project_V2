"""SQLite connection helpers for NutriTrack-AI (Member 5)."""
import os
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = os.getenv("NUTRITRACK_DB", str(BASE_DIR / "nutritrack.db"))
SCHEMA_PATH = BASE_DIR / "schema.sql"


def get_connection(db_path: str = None) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path or DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path: str = None) -> None:
    """Create the tables if they do not exist. Safe to call on every startup."""
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))


if __name__ == "__main__":
    init_db()
    print(f"Database ready at {DB_PATH}")
