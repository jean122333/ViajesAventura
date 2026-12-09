import os
import sqlite3

from dotenv import load_dotenv


def get_connection(with_db=True):
    """Abre una conexión según DB_ENGINE (sqlite o mysql)."""
    load_dotenv()
    engine = os.getenv("DB_ENGINE", "sqlite").lower()

    if engine == "mysql":
        import pymysql

        params = dict(
            host=os.getenv("MYSQL_HOST", "localhost"),
            port=int(os.getenv("MYSQL_PORT", "3306")),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", ""),
            charset="utf8mb4",
            autocommit=True,
            cursorclass=pymysql.cursors.DictCursor,
        )
        if with_db:
            params["database"] = os.getenv("MYSQL_DATABASE", "viajes_aventura")
        return pymysql.connect(**params)

    conn = sqlite3.connect(os.getenv("DB_PATH", "travel_agency.db"), isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn