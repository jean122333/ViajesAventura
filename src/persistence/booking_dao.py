"""Booking DAO (bookings, passengers). SQL only here; no business rules."""
from src.domain.booking import Booking
from src.domain.passenger import Passenger
from src.persistence import base_dao, crypto

_BOOKING_COLS = "id, user_id, departure_id, unit_price, passenger_count, status, created_at"


def _to_booking(row):
    return Booking(
        row["id"], row["user_id"], row["departure_id"], float(row["unit_price"]),
        int(row["passenger_count"]), row["status"], row["created_at"],
    )


def _to_passenger(row):
    return Passenger(row["id"], row["booking_id"], row["name"], crypto.decrypt(row["document"]))


class BookingDAO:
    @staticmethod
    def create(booking):
        # TRANSACTION NEEDED: seat check + this INSERT + passengers must be atomic.
        # created_at is filled by the DB default.
        _, new_id = base_dao.execute_write(
            "INSERT INTO booking (user_id, departure_id, unit_price, passenger_count, status) "
            "VALUES (?, ?, ?, ?, ?)",
            (booking.user_id, booking.departure_id, booking.unit_price,
             booking.passenger_count, booking.status),
        )
        return new_id

    @staticmethod
    def get(booking_id):
        row = base_dao.query(
            f"SELECT {_BOOKING_COLS} FROM booking WHERE id = ?", (booking_id,), one=True
        )
        return _to_booking(row) if row else None

    @staticmethod
    def list_by_user(user_id):
        rows = base_dao.query(
            f"SELECT {_BOOKING_COLS} FROM booking WHERE user_id = ? ORDER BY id DESC", (user_id,)
        )
        return [_to_booking(r) for r in rows]

    @staticmethod
    def add_passenger(passenger):
        # TRANSACTION NEEDED: part of the booking transaction.
        _, new_id = base_dao.execute_write(
            "INSERT INTO passenger (booking_id, name, document) VALUES (?, ?, ?)",
            (passenger.booking_id, passenger.name, crypto.encrypt(passenger.document)),
        )
        return new_id

    @staticmethod
    def list_passengers(booking_id):
        rows = base_dao.query(
            "SELECT id, booking_id, name, document FROM passenger "
            "WHERE booking_id = ? ORDER BY id",
            (booking_id,),
        )
        return [_to_passenger(r) for r in rows]
