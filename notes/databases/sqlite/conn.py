import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "cinema.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()


def create_table():
    conn.execute("""
        CREATE TABLE IF NOT EXISTS Seat (
            seat_id TEXT
            taken INT
            price REAL
        )
    """)

    conn.commit()
