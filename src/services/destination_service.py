"""Destination business rules. Errors are BusinessError with a Spanish message."""
from src.domain.destination import Destination
from src.persistence import base_dao
from src.persistence.destination_dao import DestinationDAO
from src.services.errors import BusinessError
from src.services.validation import build


def _key(name, country):
    """Case-insensitive identity of a destination (inputs are already stripped)."""
    return name.casefold(), country.casefold()


def _ensure_unique(candidate):
    for other in DestinationDAO.list(only_active=False):
        if other.id != candidate.id and _key(other.name, other.country) == _key(
            candidate.name, candidate.country
        ):
            raise BusinessError("Ya existe un destino con ese nombre y país.")


def _require(destination_id):
    destination = DestinationDAO.get(destination_id)
    if destination is None:
        raise BusinessError("El destino no existe.")
    return destination


def list_destinations(only_active=True):
    return DestinationDAO.list(only_active)


def get_destination(destination_id):
    return _require(destination_id)


def create_destination(name, country, description=""):
    destination = build(Destination, None, name, country, description)
    _ensure_unique(destination)
    destination.id = DestinationDAO.create(destination)
    return _require(destination.id)


def modify_destination(destination_id, name, country, description=""):
    _require(destination_id)
    destination = build(Destination, destination_id, name, country, description)
    _ensure_unique(destination)
    DestinationDAO.update(destination)
    return _require(destination_id)


def delete_or_withdraw_destination(destination_id):
    """With packages -> withdraw (active=0); without packages -> delete.
    Returns 'withdrawn' or 'deleted'."""
    with base_dao.transaction():
        _require(destination_id)
        if DestinationDAO.count_packages(destination_id) > 0:
            DestinationDAO.withdraw(destination_id)
            return "withdrawn"
        DestinationDAO.delete(destination_id)
        return "deleted"
