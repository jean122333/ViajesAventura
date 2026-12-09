from src.domain.entity import Entity, Field, text_field


def _active(value):
    if value not in (0, 1) or isinstance(value, bool):
        raise ValueError("El estado activo debe ser 0 o 1.")
    return int(value)


class Package(Entity):
    name = text_field("El nombre del paquete", 80, min_length=3)
    description = text_field("La descripción", 300, required=False)
    active = Field(_active)

    def __init__(self, id, name, description="", active=1):
        self.id = id
        self.name = name
        self.description = description
        self.active = active

    def validate(self):
        self._revalidate()
