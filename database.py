# database.py
import sqlite3
import json
from contextlib import contextmanager
from config import DB_PATH


@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    """Creates tables if they don't exist. Call this once at startup."""
    with get_connection() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS roadmap (
                role TEXT PRIMARY KEY,
                roadmap_data TEXT NOT NULL
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS history (
                thread_id TEXT PRIMARY KEY,
                history_data TEXT NOT NULL
            )
        ''')
        



def get_roadmap(role: str) -> list[str] | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT roadmap_data FROM roadmap WHERE role = ?", (role,)
        ).fetchone()
        return json.loads(row["roadmap_data"]) if row else None


def save_roadmap(role: str, roadmap: list[str]) -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO roadmap (role, roadmap_data) VALUES (?, ?)",
            (role, json.dumps(roadmap))
        )


def get_history(thread_id: str) -> dict | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT history_data FROM history WHERE thread_id = ?", (thread_id,)
        ).fetchone()
        return json.loads(row["history_data"]) if row else None


def save_history(thread_id: str, history: dict) -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO history (thread_id, history_data) VALUES (?, ?)",
            (thread_id, json.dumps(history))
        )