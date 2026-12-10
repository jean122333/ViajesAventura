"""Shared menu helpers: Spanish labels for stored English values, money format, error handling."""
import logging

from src.menus import inputs
from src.services import permissions
from src.services.errors import BusinessError

logger = logging.getLogger(__name__)

BOOKING_STATUS_LABELS = {
    "confirmed": "Confirmada",
    "rejected": "Rechazada (sin cupos)",
}
ROLE_LABELS = {"admin": "Administrador", "customer": "Cliente"}


def money(value):
    """Format as $1.234.567 (no decimals)."""
    return "$" + f"{value:,.0f}".replace(",", ".")


def admin_only(user):
    """True if the user is an administrator; otherwise prints the notice and returns False."""
    try:
        permissions.require_admin(user)
    except BusinessError as error:
        print(f"Aviso: {error}")
        return False
    return True


def run_safely(action, *args):
    """Run a menu action. BusinessError -> short message; any other error -> log + generic message."""
    try:
        return action(*args)
    except BusinessError as error:
        print(f"Aviso: {error}")
    except Exception:  # noqa: BLE001 - last line of defence, never show a traceback
        logger.exception("Unexpected error in %s", getattr(action, "__name__", action))
        print("Ocurrió un error inesperado. Intente nuevamente.")
    return None


def run_action(action, *args):
    """Limpia la pantalla, ejecuta la acción y espera Enter (que vuelve a limpiar)."""
    inputs.clear_screen()
    result = run_safely(action, *args)
    inputs.pause()
    return result
