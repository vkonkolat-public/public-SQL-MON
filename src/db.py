import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().parent / "database.db"

def configure_database_path(path):
    global DATABASE_PATH
    DATABASE_PATH = Path(path).resolve()

def get_connection():
    con = sqlite3.connect(DATABASE_PATH)
    con.execute("PRAGMA foreign_keys = ON")
    # row_factory allows row["column_name"] instead of row[int:magic_number]
    con.row_factory = sqlite3.Row
    return con

def execute(sql, params=None):
    con = get_connection()
    try:
        result = con.execute(sql, params or [])
        con.commit()
        return result.lastrowid
    finally:
        con.close()

def query(sql, params=None):
    con = get_connection()
    try:
        return con.execute(sql, params or []).fetchall()
    finally:
        con.close()
