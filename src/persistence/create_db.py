"""Database schema initializer for SQLite and MySQL (creates the 7 tables)."""
import os
from contextlib import closing
from dotenv import load_dotenv

from src.persistence.connection import get_connection

SQLITE_TABLES = [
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

MYSQL_TABLES = [
    """CREATE TABLE IF NOT EXISTS destination (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(150) NOT NULL,
        country VARCHAR(100) NOT NULL,
        description VARCHAR(500) NOT NULL DEFAULT '',
        active TINYINT(1) NOT NULL DEFAULT 1 CHECK (active IN (0, 1)),
        UNIQUE (name, country)
    ) ENGINE=InnoDB""",
    """CREATE TABLE IF NOT EXISTS user_account (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(150) NOT NULL,
        email VARCHAR(150) NOT NULL UNIQUE,
        password_hash VARCHAR(255) NOT NULL,
        role VARCHAR(20) NOT NULL CHECK (role IN ('admin', 'customer'))
    ) ENGINE=InnoDB""",
    """CREATE TABLE IF NOT EXISTS travel_package (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(150) NOT NULL UNIQUE,
        description VARCHAR(500) NOT NULL DEFAULT '',
        active TINYINT(1) NOT NULL DEFAULT 1 CHECK (active IN (0, 1))
    ) ENGINE=InnoDB""",
    """CREATE TABLE IF NOT EXISTS package_stage (
        id INT AUTO_INCREMENT PRIMARY KEY,
        package_id INT NOT NULL,
        destination_id INT NOT NULL,
        position INT NOT NULL CHECK (position >= 1),
        cost DECIMAL(10, 2) NOT NULL CHECK (cost >= 0),
        UNIQUE (package_id, position),
        UNIQUE (package_id, destination_id),
        FOREIGN KEY (package_id) REFERENCES travel_package (id),
        FOREIGN KEY (destination_id) REFERENCES destination (id)
    ) ENGINE=InnoDB""",
    """CREATE TABLE IF NOT EXISTS package_departure (
        id INT AUTO_INCREMENT PRIMARY KEY,
        package_id INT NOT NULL,
        start_date VARCHAR(20) NOT NULL,
        end_date VARCHAR(20) NOT NULL,
        price DECIMAL(10, 2) NOT NULL CHECK (price > 0),
        total_seats INT NOT NULL CHECK (total_seats > 0),
        CHECK (end_date >= start_date),
        UNIQUE (package_id, start_date),
        FOREIGN KEY (package_id) REFERENCES travel_package (id)
    ) ENGINE=InnoDB""",
    """CREATE TABLE IF NOT EXISTS booking (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        departure_id INT NOT NULL,
        unit_price DECIMAL(10, 2) NOT NULL CHECK (unit_price >= 0),
        passenger_count INT NOT NULL CHECK (passenger_count > 0),
        status VARCHAR(20) NOT NULL CHECK (status IN ('confirmed', 'rejected')),
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES user_account (id),
        FOREIGN KEY (departure_id) REFERENCES package_departure (id)
    ) ENGINE=InnoDB""",
    """CREATE TABLE IF NOT EXISTS passenger (
        id INT AUTO_INCREMENT PRIMARY KEY,
        booking_id INT NOT NULL,
        name VARCHAR(150) NOT NULL,
        document VARCHAR(50) NOT NULL,
        UNIQUE (booking_id, document),
        FOREIGN KEY (booking_id) REFERENCES booking (id)
    ) ENGINE=InnoDB""",
]


def create_mysql_database():
    """Create the MySQL schema/database if it does not exist yet."""
    load_dotenv()
    db_name = os.getenv("MYSQL_DATABASE", "viajes_aventura")
    with closing(get_connection(with_db=False)) as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )


def create_db():
    """Create all tables for the configured DB_ENGINE (idempotent)."""
    load_dotenv()
    engine = os.getenv("DB_ENGINE", "sqlite").lower()

    if engine == "mysql":
        create_mysql_database()
        with closing(get_connection(with_db=True)) as conn:
            with conn.cursor() as cur:
                for ddl in MYSQL_TABLES:
                    cur.execute(ddl)
        return

    with closing(get_connection()) as conn:
        for ddl in SQLITE_TABLES:
            conn.execute(ddl)


if __name__ == "__main__":
    os.environ["DB_ENGINE"] = "mysql"
    create_db()
    print("MySQL database and 7 tables created successfully.")