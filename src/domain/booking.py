from src.domain.entity import Entity, Field, is_int, is_number

VALID_STATUSES = ("confirmed", "rejected")


def _status(value):
    if value not in VALID_STATUSES:
        raise ValueError("Estado de reserva inválido.")
    return value


def _passenger_count(value):
    if not is_int(value) or value < 1:
        raise ValueError("La reserva necesita al menos un pasajero.")
    return value


def _unit_price(value):
    if not is_number(value) or value < 0:
        raise ValueError("El precio no puede ser negativo.")
    return value


class Booking(Entity):
    status = Field(_status)  # 'confirmed' | 'rejected'
    passenger_count = Field(_passenger_count)
    unit_price = Field(_unit_price)

    def __init__(self, id, user_id, departure_id, unit_price, passenger_count, status, created_at=None):
        self.id = id
        self.user_id = user_id
        self.departure_id = departure_id
        self.unit_price = unit_price
        self.passenger_count = passenger_count
        self.status = status
        self.created_at = created_at

    def validate(self):
        self._revalidate()
