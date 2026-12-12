import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "crowd_safety.db"

def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)

def init_db():
    with _connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS observations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                people_count INTEGER NOT NULL,
                density TEXT NOT NULL,
                risk_level TEXT NOT NULL,
                risk_score INTEGER NOT NULL
            )
        """)

def save_observation(count, risk):
    init_db()
    with _connect() as conn:
        conn.execute(
            "INSERT INTO observations(timestamp, people_count, density, risk_level, risk_score) VALUES (?, ?, ?, ?, ?)",
            (datetime.now().isoformat(timespec="seconds"), int(count), risk["density"], risk["risk_level"], int(risk["risk_score"]))
        )

def fetch_observations(limit=1000):
    init_db()
    with _connect() as conn:
        cur = conn.execute(
            "SELECT timestamp, people_count, density, risk_level, risk_score FROM observations ORDER BY id DESC LIMIT ?",
            (int(limit),)
        )
        return list(reversed(cur.fetchall()))
