"""Bridge between domain validation (ValueError) and the service layer (BusinessError)."""
from src.services.errors import BusinessError


def build(entity_class, *args):
    """Create and validate a domain object; any domain error becomes a BusinessError."""
    try:
        entity = entity_class(*args)
        entity.validate()
    except ValueError as error:
        raise BusinessError(str(error)) from error
    return entity
