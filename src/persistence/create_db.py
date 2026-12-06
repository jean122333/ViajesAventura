"""Provisional schema (SQLite). Creates the 7 tables if they do not exist."""
from contextlib import closing

from src.persistence.connection import get_connection

TABLES = [
    """CREATE TABLE IF NOT EXISTS destination (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        country TEXT NOT NULL,
        description TEXT NOT NULL DEFAULT '',
        active INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1)),
        UNIQUE (name, country)
    )""",
    """CREATE TABLE IF NOT EXISTS user_account (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL CHECK (role IN ('admin', 'customer'))
    )""",
    """CREATE TABLE IF NOT EXISTS travel_package (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE,
        description TEXT NOT NULL DEFAULT '',
        active INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1))
    )""",
    """CREATE TABLE IF NOT EXISTS package_stage (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        package_id INTEGER NOT NULL REFERENCES travel_package (id),
        destination_id INTEGER NOT NULL REFERENCES destination (id),
        position INTEGER NOT NULL CHECK (position >= 1),
        cost REAL NOT NULL CHECK (cost >= 0),
        UNIQUE (package_id, position),
        UNIQUE (package_id, destination_id)
    )""",
    """CREATE TABLE IF NOT EXISTS package_departure (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        package_id INTEGER NOT NULL REFERENCES travel_package (id),
        start_date TEXT NOT NULL,
        end_date TEXT NOT NULL,
        price REAL NOT NULL CHECK (price > 0),
        total_seats INTEGER NOT NULL CHECK (total_seats > 0),
        CHECK (end_date >= start_date),
        UNIQUE (package_id, start_date)
    )""",
    """CREATE TABLE IF NOT EXISTS booking (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL REFERENCES user_account (id),
        departure_id INTEGER NOT NULL REFERENCES package_departure (id),
        unit_price REAL NOT NULL CHECK (unit_price >= 0),
        passenger_count INTEGER NOT NULL CHECK (passenger_count > 0),
        status TEXT NOT NULL CHECK (status IN ('confirmed', 'rejected')),
        created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )""",
    """CREATE TABLE IF NOT EXISTS passenger (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        booking_id INTEGER NOT NULL REFERENCES booking (id),
        name TEXT NOT NULL,
        document TEXT NOT NULL,
        UNIQUE (booking_id, document)
    )""",
]


def create_db():
    """Create all tables (idempotent)."""
    with closing(get_connection()) as conn:
        for ddl in TABLES:
            conn.execute(ddl)
