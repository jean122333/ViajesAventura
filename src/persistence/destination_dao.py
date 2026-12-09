"""Destination DAO. SQL only here; uses base_dao."""
from src.domain.destination import Destination
from src.persistence import base_dao

_COLUMNS = "id, name, country, description, active"


def _to_destination(row):
    return Destination(row["id"], row["name"], row["country"], row["description"], row["active"])


class DestinationDAO:
    @staticmethod
    def create(destination):
        _, new_id = base_dao.execute_write(
            "INSERT INTO destination (name, country, description, active) VALUES (?, ?, ?, ?)",
            (destination.name, destination.country, destination.description, destination.active),
        )
        return new_id

    @staticmethod
    def get(destination_id):
        row = base_dao.query(
            f"SELECT {_COLUMNS} FROM destination WHERE id = ?", (destination_id,), one=True
        )
        return _to_destination(row) if row else None

    @staticmethod
    def list(only_active=True):
        sql = f"SELECT {_COLUMNS} FROM destination"
        if only_active:
            sql += " WHERE active = 1"
        rows = base_dao.query(sql + " ORDER BY name, country")
        return [_to_destination(r) for r in rows]

    @staticmethod
    def update(destination):
        rows, _ = base_dao.execute_write(
            "UPDATE destination SET name = ?, country = ?, description = ? WHERE id = ?",
            (destination.name, destination.country, destination.description, destination.id),
        )
        return rows

    @staticmethod
    def withdraw(destination_id):
        rows, _ = base_dao.execute_write(
            "UPDATE destination SET active = 0 WHERE id = ?", (destination_id,)
        )
        return rows

    @staticmethod
    def delete(destination_id):
        rows, _ = base_dao.execute_write("DELETE FROM destination WHERE id = ?", (destination_id,))
        return rows

    @staticmethod
    def count_packages(destination_id):
        row = base_dao.query(
            "SELECT COUNT(DISTINCT package_id) AS total FROM package_stage WHERE destination_id = ?",
            (destination_id,),
            one=True,
        )
        return int(row["total"])
