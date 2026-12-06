import sqlite3
from contextlib import contextmanager
from pathlib import Path

from config import DATABASE_PATH


def _connect():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def get_db():
    conn = _connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    with get_db() as conn:
        conn.executescript(schema)
        doctor_columns = {row["name"] for row in conn.execute("PRAGMA table_info(doctors)").fetchall()}
        doctor_migrations = {
            "slug": "TEXT",
            "photo_url": "TEXT",
            "experience_years": "INTEGER NOT NULL DEFAULT 10",
            "consultation_fee": "REAL NOT NULL DEFAULT 500",
            "username": "TEXT",
            "password": "TEXT",
        }
        for column, definition in doctor_migrations.items():
            if column not in doctor_columns:
                conn.execute(f"ALTER TABLE doctors ADD COLUMN {column} {definition}")
        token_columns = {row["name"] for row in conn.execute("PRAGMA table_info(tokens)").fetchall()}
        if "appointment_date" not in token_columns:
            conn.execute("ALTER TABLE tokens ADD COLUMN appointment_date TEXT")
        if "appointment_time" not in token_columns:
            conn.execute("ALTER TABLE tokens ADD COLUMN appointment_time TEXT")
