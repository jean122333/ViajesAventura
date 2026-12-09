"""Booking business rules. Seat check and INSERT run in ONE transaction."""
from src.domain.booking import Booking
from src.domain.passenger import Passenger
from src.persistence import base_dao
from src.persistence.booking_dao import BookingDAO
from src.persistence.package_dao import PackageDAO
from src.services import package_service
from src.services.errors import BusinessError
from src.services.validation import build

MAX_PASSENGERS = 20


def _clean_passengers(passengers):
    """Validate passenger dicts ({'name', 'document'}); returns Passenger objects."""
    if not passengers:
        raise BusinessError("Debe indicar al menos un pasajero.")
    if len(passengers) > MAX_PASSENGERS:
        raise BusinessError(f"Una reserva admite como máximo {MAX_PASSENGERS} pasajeros.")
    cleaned, documents = [], set()
    for item in passengers:
        passenger = build(Passenger, None, 0, item.get("name"), item.get("document"))
        if passenger.document.casefold() in documents:
            raise BusinessError(f"El documento {passenger.document} está repetido en la reserva.")
        documents.add(passenger.document.casefold())
        cleaned.append(passenger)
    return cleaned


def book(user_id, departure_id, passengers):
    """Create a booking. Without enough seats it is stored as 'rejected' and returned."""
    cleaned = _clean_passengers(passengers)
    with base_dao.transaction():
        departure = package_service.get_departure(departure_id)
        if not package_service.is_offerable(departure.package_id):
            raise BusinessError(
                "El paquete no está disponible para reservas (requiere 2 o más etapas y estar activo)."
            )
        available = departure.total_seats - PackageDAO.occupied_seats(departure_id)
        status = "confirmed" if len(cleaned) <= available else "rejected"
        booking = build(Booking, None, user_id, departure_id, departure.price, len(cleaned), status)
        booking.id = BookingDAO.create(booking)
        if status == "confirmed":
            for passenger in cleaned:
                passenger.booking_id = booking.id
                BookingDAO.add_passenger(passenger)
        return BookingDAO.get(booking.id)


def list_by_user(user_id):
    return BookingDAO.list_by_user(user_id)


def get_user_booking(user_id, booking_id):
    """Booking with its passengers. A booking of another user is reported as not found."""
    booking = BookingDAO.get(booking_id)
    if booking is None or booking.user_id != user_id:
        raise BusinessError("La reserva no existe.")
    return booking, BookingDAO.list_passengers(booking_id)
