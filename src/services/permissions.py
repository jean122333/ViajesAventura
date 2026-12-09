"""Role rules: only admin creates/modifies/withdraws packages and destinations;
customers book and see their own history."""
from src.services.errors import BusinessError


def is_admin(user):
    return user is not None and user.role == "admin"


def require_admin(user):
    if not is_admin(user):
        raise BusinessError("Acción permitida solo para administradores.")
