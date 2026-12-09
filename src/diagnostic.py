"""System and database diagnostic script for ViajesAventura."""
import os
from contextlib import closing
from dotenv import load_dotenv

from src.persistence.base_dao import query
from src.persistence.connection import get_connection
from src.persistence.crypto import DataKeyError, check_key

EXPECTED_TABLES = [
    "destination",
    "user_account",
    "travel_package",
    "package_stage",
    "package_departure",
    "booking",
    "passenger",
]


def run_diagnostic():
    load_dotenv()
    engine = os.getenv("DB_ENGINE", "sqlite").lower()

    print("=== VIAJES AVENTURA - SYSTEM DIAGNOSTIC ===")
    print(f"[INFO] Configured DB_ENGINE: {engine}")

    # 1. Verify DATA_KEY encryption key
    try:
        check_key()
        print("[OK] DATA_KEY is present and valid.")
    except DataKeyError as exc:
        print(f"[ERROR] Encryption key check failed: {exc}")

    if engine == "mysql":
        host = os.getenv("MYSQL_HOST", "localhost")
        port = os.getenv("MYSQL_PORT", "3306")
        user = os.getenv("MYSQL_USER", "root")
        db_name = os.getenv("MYSQL_DATABASE", "viajes_aventura")
        print(f"[INFO] MySQL Target: {user}@{host}:{port}/{db_name}")
    else:
        db_path = os.getenv("DB_PATH", "travel_agency.db")
        print(f"[INFO] SQLite File: {db_path}")

    # 2. Test database connection
    try:
        with closing(get_connection()) as conn:
            if engine == "mysql":
                with conn.cursor() as cur:
                    cur.execute("SELECT VERSION() AS version")
                    version = cur.fetchone()["version"]
                print(f"[OK] MySQL connection successful (Server v{version})")
            else:
                version = conn.execute("SELECT sqlite_version()").fetchone()[0]
                fk_status = conn.execute("PRAGMA foreign_keys").fetchone()[0]
                print(f"[OK] SQLite connection successful (v{version}, foreign_keys={fk_status})")
    except Exception as exc:
        print(f"[ERROR] Could not connect to database: {exc}")
        return

    # 3. Verify tables and record counts
    print("\n--- Table Verification ---")
    missing_tables = []
    for table in EXPECTED_TABLES:
        try:
            result = query(f"SELECT COUNT(*) AS total FROM {table}", one=True)
            print(f"[OK] {table:<20} -> {result['total']} record(s)")
        except Exception as exc:
            missing_tables.append(table)
            print(f"[MISSING/ERROR] {table:<20} -> {exc}")

    print("\n--- Diagnostic Summary ---")
    if missing_tables:
        print(
            f"[WARNING] Missing or inaccessible tables: {', '.join(missing_tables)}. "
            "Run 'python -m src.persistence.create_db' first."
        )
    else:
        print("[OK] All 7 tables exist and are accessible.")


if __name__ == "__main__":
    run_diagnostic()