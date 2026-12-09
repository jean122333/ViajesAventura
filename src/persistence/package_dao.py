"""Package DAO (packages, stages, departures). SQL only here; no business rules."""
from src.domain.package import Package
from src.domain.package_departure import PackageDeparture
from src.domain.package_stage import PackageStage
from src.persistence import base_dao


def _to_package(row):
    return Package(row["id"], row["name"], row["description"], row["active"])


def _to_stage(row):
    return PackageStage(
        row["id"], row["package_id"], row["destination_id"], row["position"], float(row["cost"])
    )


def _to_departure(row):
    return PackageDeparture(
        row["id"], row["package_id"], row["start_date"], row["end_date"],
        float(row["price"]), int(row["total_seats"]),
    )


class PackageDAO:
    @staticmethod
    def create(package):
        _, new_id = base_dao.execute_write(
            "INSERT INTO travel_package (name, description, active) VALUES (?, ?, ?)",
            (package.name, package.description, package.active),
        )
        return new_id

    @staticmethod
    def get(package_id):
        row = base_dao.query(
            "SELECT id, name, description, active FROM travel_package WHERE id = ?",
            (package_id,), one=True,
        )
        return _to_package(row) if row else None

    @staticmethod
    def list(only_active=True):
        sql = "SELECT id, name, description, active FROM travel_package"
        if only_active:
            sql += " WHERE active = 1"
        return [_to_package(r) for r in base_dao.query(sql + " ORDER BY name")]

    @staticmethod
    def add_stage(stage):
        # TRANSACTION NEEDED (service level): check "no bookings" + insert together.
        _, new_id = base_dao.execute_write(
            "INSERT INTO package_stage (package_id, destination_id, position, cost) "
            "VALUES (?, ?, ?, ?)",
            (stage.package_id, stage.destination_id, stage.position, stage.cost),
        )
        return new_id

    @staticmethod
    def list_stages(package_id):
        rows = base_dao.query(
            "SELECT id, package_id, destination_id, position, cost FROM package_stage "
            "WHERE package_id = ? ORDER BY position",
            (package_id,),
        )
        return [_to_stage(r) for r in rows]

    @staticmethod
    def total_cost(package_id):
        row = base_dao.query(
            "SELECT COALESCE(SUM(cost), 0) AS total FROM package_stage WHERE package_id = ?",
            (package_id,), one=True,
        )
        return float(row["total"])

    @staticmethod
    def create_departure(departure):
        _, new_id = base_dao.execute_write(
            "INSERT INTO package_departure (package_id, start_date, end_date, price, total_seats) "
            "VALUES (?, ?, ?, ?, ?)",
            (departure.package_id, departure.start_date, departure.end_date,
             departure.price, departure.total_seats),
        )
        return new_id

    @staticmethod
    def get_departure(departure_id):
        row = base_dao.query(
            "SELECT id, package_id, start_date, end_date, price, total_seats "
            "FROM package_departure WHERE id = ?",
            (departure_id,), one=True,
        )
        return _to_departure(row) if row else None

    @staticmethod
    def list_departures(package_id):
        rows = base_dao.query(
            "SELECT id, package_id, start_date, end_date, price, total_seats "
            "FROM package_departure WHERE package_id = ? ORDER BY start_date",
            (package_id,),
        )
        return [_to_departure(r) for r in rows]

    @staticmethod
    def occupied_seats(departure_id):
        # TRANSACTION NEEDED: must run in the same transaction as the booking INSERT.
        row = base_dao.query(
            "SELECT COALESCE(SUM(passenger_count), 0) AS total FROM booking "
            "WHERE departure_id = ? AND status = 'confirmed'",
            (departure_id,), one=True,
        )
        return int(row["total"])

    @staticmethod
    def count_bookings(package_id):
        """Bookings of any status over any departure of the package."""
        row = base_dao.query(
            "SELECT COUNT(*) AS total FROM booking b "
            "JOIN package_departure d ON d.id = b.departure_id WHERE d.package_id = ?",
            (package_id,), one=True,
        )
        return int(row["total"])
