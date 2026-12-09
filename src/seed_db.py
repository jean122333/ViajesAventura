"""Database seed script: populates the 7 tables with initial demo data (idempotent)."""
import hashlib
from dotenv import load_dotenv

from src.persistence.base_dao import execute_write, query, transaction
from src.persistence.create_db import create_db
from src.persistence.crypto import encrypt


def _temp_hash(plain_password):
    return hashlib.sha256(plain_password.encode("utf-8")).hexdigest()


def _get_or_create_destination(name, country, description):
    row = query(
        "SELECT id FROM destination WHERE name = ? AND country = ?",
        (name, country),
        one=True,
    )
    if row:
        return row["id"]
    _, new_id = execute_write(
        "INSERT INTO destination (name, country, description, active) VALUES (?, ?, ?, 1)",
        (name, country, description),
    )
    return new_id


def _get_or_create_user(name, email, plain_password, role):
    row = query("SELECT id FROM user_account WHERE email = ?", (email,), one=True)
    if row:
        return row["id"]
    _, new_id = execute_write(
        "INSERT INTO user_account (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
        (name, email, _temp_hash(plain_password), role),
    )
    return new_id


def _get_or_create_package(name, description):
    row = query("SELECT id FROM travel_package WHERE name = ?", (name,), one=True)
    if row:
        return row["id"]
    _, new_id = execute_write(
        "INSERT INTO travel_package (name, description, active) VALUES (?, ?, 1)",
        (name, description),
    )
    return new_id


def seed_db():
    """Create tables if needed and insert initial sample records safely."""
    load_dotenv()
    create_db()

    with transaction():
        # 1. Destinations
        torres_id = _get_or_create_destination(
            "Torres del Paine",
            "Chile",
            "Granite peaks, glaciers, and turquoise lakes in Chilean Patagonia.",
        )
        atacama_id = _get_or_create_destination(
            "San Pedro de Atacama",
            "Chile",
            "Salt flats, geysers, and stargazing in the Atacama Desert.",
        )
        chiloe_id = _get_or_create_destination(
            "Chiloé Island",
            "Chile",
            "Wooden churches, stilt houses (palafitos), and coastal culture.",
        )

        # 2. Users (admin and customer)
        _get_or_create_user(
            "Admin Viajes",
            "admin@viajesaventura.cl",
            "Admin123!",
            "admin",
        )
        customer_id = _get_or_create_user(
            "Camila Rojas",
            "camila@example.com",
            "Customer123!",
            "customer",
        )

        # 3. Travel Packages
        patagonia_pkg_id = _get_or_create_package(
            "Patagonia & Chiloé Explorer",
            "7-day circuit combining Patagonian trekking and Chiloé island heritage.",
        )
        north_pkg_id = _get_or_create_package(
            "Atacama Desert Adventure",
            "4-day expedition through Valle de la Luna and El Tatio geysers.",
        )

        # 4. Package Stages
        stages = [
            (patagonia_pkg_id, chiloe_id, 1, 180.00),
            (patagonia_pkg_id, torres_id, 2, 420.00),
            (north_pkg_id, atacama_id, 1, 310.00),
        ]
        for pkg_id, dest_id, position, cost in stages:
            exists = query(
                "SELECT id FROM package_stage WHERE package_id = ? AND position = ?",
                (pkg_id, position),
                one=True,
            )
            if not exists:
                execute_write(
                    "INSERT INTO package_stage (package_id, destination_id, position, cost) "
                    "VALUES (?, ?, ?, ?)",
                    (pkg_id, dest_id, position, cost),
                )

        # 5. Package Departures
        dep_patagonia = query(
            "SELECT id FROM package_departure WHERE package_id = ? AND start_date = ?",
            (patagonia_pkg_id, "2026-12-15"),
            one=True,
        )
        if dep_patagonia:
            dep_patagonia_id = dep_patagonia["id"]
        else:
            _, dep_patagonia_id = execute_write(
                "INSERT INTO package_departure (package_id, start_date, end_date, price, total_seats) "
                "VALUES (?, ?, ?, ?, ?)",
                (patagonia_pkg_id, "2026-12-15", "2026-12-22", 750.00, 20),
            )

        dep_atacama = query(
            "SELECT id FROM package_departure WHERE package_id = ? AND start_date = ?",
            (north_pkg_id, "2027-01-10"),
            one=True,
        )
        if not dep_atacama:
            execute_write(
                "INSERT INTO package_departure (package_id, start_date, end_date, price, total_seats) "
                "VALUES (?, ?, ?, ?, ?)",
                (north_pkg_id, "2027-01-10", "2027-01-14", 450.00, 15),
            )

        # 6. Sample Booking & Encrypted Passengers (only if no bookings exist yet)
        existing_bookings = query("SELECT COUNT(*) AS total FROM booking", one=True)
        if existing_bookings["total"] == 0:
            _, booking_id = execute_write(
                "INSERT INTO booking (user_id, departure_id, unit_price, passenger_count, status) "
                "VALUES (?, ?, ?, ?, ?)",
                (customer_id, dep_patagonia_id, 750.00, 2, "confirmed"),
            )
            passengers = [
                (booking_id, "Camila Rojas", "18.456.789-2"),
                (booking_id, "Matías Soto", "19.123.456-K"),
            ]
            for b_id, p_name, p_doc in passengers:
                execute_write(
                    "INSERT INTO passenger (booking_id, name, document) VALUES (?, ?, ?)",
                    (b_id, p_name, encrypt(p_doc)),
                )

    print("Database seeded successfully with initial data.")


if __name__ == "__main__":
    seed_db()