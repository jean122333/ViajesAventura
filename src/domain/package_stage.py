from src.domain.entity import Entity, Field, is_int, is_number


def _position(value):
    if not is_int(value) or value < 1:
        raise ValueError("El orden debe ser un entero de 1 o mayor.")
    return value


def _cost(value):
    if not is_number(value) or value < 0:
        raise ValueError("El costo debe ser un número mayor o igual a 0.")
    return value


class PackageStage(Entity):
    position = Field(_position)
    cost = Field(_cost)

    def __init__(self, id, package_id, destination_id, position, cost):
        self.id = id
        self.package_id = package_id
        self.destination_id = destination_id
        self.position = position
        self.cost = cost

    def validate(self):
        self._revalidate()
