import re
from datetime import date

from src.domain.entity import Entity, Field, is_int, is_number

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def parse_date(text):
    """Strict 'YYYY-MM-DD' parser; raises ValueError (Spanish message)."""
    if not isinstance(text, str) or not _DATE_RE.match(text.strip()):
        raise ValueError("Fecha inválida. Use el formato AAAA-MM-DD.")
    try:
        return date.fromisoformat(text.strip())
    except ValueError:
        raise ValueError("Fecha inválida. Use el formato AAAA-MM-DD.") from None


def _iso_date(value):
    return parse_date(value).isoformat()


def _price(value):
    if not is_number(value) or value <= 0:
        raise ValueError("El precio debe ser mayor que 0.")
    return value


def _seats(value):
    if not is_int(value) or value <= 0:
        raise ValueError("Los cupos deben ser un entero mayor que 0.")
    return value


class PackageDeparture(Entity):
    start_date = Field(_iso_date)  # 'YYYY-MM-DD'
    end_date = Field(_iso_date)
    price = Field(_price)
    total_seats = Field(_seats)

    def __init__(self, id, package_id, start_date, end_date, price, total_seats):
        self.id = id
        self.package_id = package_id
        self.start_date = start_date
        self.end_date = end_date
        self.price = price
        self.total_seats = total_seats

    def validate(self):
        self._revalidate()
        if self.end_date < self.start_date:  # ISO dates compare correctly as text
            raise ValueError("La fecha de fin no puede ser anterior a la de inicio.")
