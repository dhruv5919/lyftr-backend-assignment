import sqlite3
import os


def get_db_path():
    db_url = os.getenv("DATABASE_URL", "sqlite:///./app.db")
    return db_url.replace("sqlite:///", "")


def init_db():
    conn = sqlite3.connect(get_db_path())
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS messages (
        message_id TEXT PRIMARY KEY,
        from_msisdn TEXT NOT NULL,
        to_msisdn TEXT NOT NULL,
        ts TEXT NOT NULL,
        text TEXT,
        created_at TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()
