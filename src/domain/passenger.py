import re

from src.domain.entity import Entity, Field, text_field, require_text

_DOCUMENT_RE = re.compile(r"^[A-Za-z0-9.\-]{5,20}$")


def _document(value):
    document = require_text(value, "El documento", 20, min_length=5)
    if not _DOCUMENT_RE.match(document):
        raise ValueError("El documento solo admite letras, números, puntos y guiones (5 a 20 caracteres).")
    return document


class Passenger(Entity):
    name = text_field("El nombre del pasajero", 60, min_length=2)
    document = Field(_document)

    def __init__(self, id, booking_id, name, document):
        self.id = id
        self.booking_id = booking_id
        self.name = name
        self.document = document

    def validate(self):
        self._revalidate()
