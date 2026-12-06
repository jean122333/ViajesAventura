"""Provisional SQLite connection (SCRUM-27 will replace it with the same interface)."""
import os
import sqlite3

from dotenv import load_dotenv

DEFAULT_DB_PATH = "travel_agency.db"


def get_connection():
    """Open a new connection. DB_PATH is read on every call, never at import time."""
    load_dotenv()  # does not override variables already set in the environment
    path = os.getenv("DB_PATH", DEFAULT_DB_PATH)
    # isolation_level=None: autocommit; transactions are handled explicitly in base_dao.
    conn = sqlite3.connect(path, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn
