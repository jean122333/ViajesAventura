"""Unit tests for the persistence layer (connection, base_dao, and create_db)."""
import os
import sqlite3
import tempfile
import unittest
from contextlib import closing

from src.persistence.base_dao import execute_write, query, transaction
from src.persistence.connection import get_connection
from src.persistence.create_db import create_db


class TestPersistence(unittest.TestCase):
    def setUp(self):
        self._prev_engine = os.environ.get("DB_ENGINE")
        self._prev_path = os.environ.get("DB_PATH")

        self.db_fd, self.db_path = tempfile.mkstemp(suffix=".db")
        os.environ["DB_ENGINE"] = "sqlite"
        os.environ["DB_PATH"] = self.db_path

        create_db()

    def tearDown(self):
        os.close(self.db_fd)
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

        if self._prev_engine is None:
            os.environ.pop("DB_ENGINE", None)
        else:
            os.environ["DB_ENGINE"] = self._prev_engine

        if self._prev_path is None:
            os.environ.pop("DB_PATH", None)
        else:
            os.environ["DB_PATH"] = self._prev_path

    def test_connection_enables_foreign_keys(self):
        with closing(get_connection()) as conn:
            row = conn.execute("PRAGMA foreign_keys").fetchone()
            self.assertEqual(row[0], 1)

    def test_create_db_creates_all_tables_idempotently(self):
        # Calling create_db() a second time should not fail
        create_db()

        rows = query(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
        )
        created_tables = {row["name"] for row in rows}
        expected_tables = {
            "destination",
            "user_account",
            "travel_package",
            "package_stage",
            "package_departure",
            "booking",
            "passenger",
        }
        self.assertEqual(created_tables, expected_tables)

    def test_insert_and_query_rows(self):
        affected, first_id = execute_write(
            "INSERT INTO destination (name, country, description) VALUES (?, ?, ?)",
            ("Torres del Paine", "Chile", "National park in Patagonia"),
        )
        self.assertEqual(affected, 1)
        self.assertEqual(first_id, 1)

        execute_write(
            "INSERT INTO destination (name, country, description) VALUES (?, ?, ?)",
            ("San Pedro de Atacama", "Chile", "Desert plateau"),
        )

        single = query("SELECT * FROM destination WHERE id = ?", (first_id,), one=True)
        self.assertIsNotNone(single)
        self.assertEqual(single["name"], "Torres del Paine")
        self.assertEqual(single["country"], "Chile")

        missing = query("SELECT * FROM destination WHERE id = ?", (999,), one=True)
        self.assertIsNone(missing)

        all_rows = query("SELECT * FROM destination ORDER BY id ASC")
        self.assertEqual(len(all_rows), 2)

    def test_update_and_delete_return_affected_rows(self):
        _, dest_id = execute_write(
            "INSERT INTO destination (name, country) VALUES (?, ?)",
            ("Chiloé", "Chile"),
        )

        updated, _ = execute_write(
            "UPDATE destination SET active = ? WHERE id = ?",
            (0, dest_id),
        )
        self.assertEqual(updated, 1)

        row = query("SELECT active FROM destination WHERE id = ?", (dest_id,), one=True)
        self.assertEqual(row["active"], 0)

        deleted, _ = execute_write("DELETE FROM destination WHERE id = ?", (dest_id,))
        self.assertEqual(deleted, 1)

    def test_transaction_commits_all_changes(self):
        with transaction():
            execute_write(
                "INSERT INTO travel_package (name, description) VALUES (?, ?)",
                ("Patagonia Express", "5 days south"),
            )
            execute_write(
                "INSERT INTO travel_package (name, description) VALUES (?, ?)",
                ("Atacama Stars", "4 days north"),
            )

        packages = query("SELECT * FROM travel_package")
        self.assertEqual(len(packages), 2)

    def test_transaction_rolls_back_on_exception(self):
        with self.assertRaises(RuntimeError):
            with transaction():
                execute_write(
                    "INSERT INTO travel_package (name, description) VALUES (?, ?)",
                    ("Rollback Trip", "Should not persist"),
                )
                raise RuntimeError("Simulated failure inside transaction")

        packages = query("SELECT * FROM travel_package")
        self.assertEqual(len(packages), 0)

    def test_foreign_key_constraint_is_enforced(self):
        with self.assertRaises(sqlite3.IntegrityError):
            execute_write(
                "INSERT INTO package_stage (package_id, destination_id, position, cost) "
                "VALUES (?, ?, ?, ?)",
                (999, 999, 1, 150.0),
            )


if __name__ == "__main__":
    unittest.main()