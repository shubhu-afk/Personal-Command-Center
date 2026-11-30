# SQLite database setup and shared query helpers
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
DB = DATA / "command_center.db"


# Creates the tables required by the application
def initialize():
    with sqlite3.connect(DB) as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY, title TEXT NOT NULL,
            priority TEXT NOT NULL, due_date TEXT DEFAULT '',
            completed INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY, title TEXT NOT NULL,
            content TEXT DEFAULT '', updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS entries (
            id INTEGER PRIMARY KEY, description TEXT NOT NULL,
            amount REAL NOT NULL, category TEXT NOT NULL,
            kind TEXT NOT NULL, entry_date TEXT NOT NULL
        );
        """)


# Reads rows from the local database
def read(query, values=()):
    with sqlite3.connect(DB) as con:
        return con.execute(query, values).fetchall()


# Saves a database change
def write(query, values=()):
    with sqlite3.connect(DB) as con:
        cur = con.execute(query, values)
        con.commit()
        return cur.lastrowid
