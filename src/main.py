"""Entry point: python -m src.main (run from the project root)."""
import logging
from pathlib import Path

from dotenv import load_dotenv

from src.menus import inputs
from src.menus.booking_menu import booking_menu
from src.menus.common import ROLE_LABELS
from src.menus.destination_menu import destination_menu
from src.menus.package_menu import package_menu
from src.menus.user_menu import log_out, safe_log_in, safe_register
from src.persistence import crypto
from src.persistence.create_db import create_db
from src.services import permissions

LOG_PATH = Path(__file__).resolve().parent.parent / "logs" / "app.log"


def setup_logging():
    LOG_PATH.parent.mkdir(exist_ok=True)
    logging.basicConfig(
        filename=LOG_PATH,
        level=logging.WARNING,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        encoding="utf-8",
    )


def _guest_menu():
    """Returns the logged-in user or None (None also when the user chooses to exit)."""
    print("\n=== VIAJES AVENTURA ===")
    print("1. Iniciar sesión")
    print("2. Registrarse")
    print("0. Salir")
    return inputs.ask_option("Seleccione una opción", ["1", "2", "0"])


def _session_options(user):
    """List of (label, action) for the user's role."""
    if permissions.is_admin(user):
        return [
            ("Gestión de destinos", lambda: destination_menu(user)),
            ("Gestión de paquetes", lambda: package_menu(user)),
        ]
    return [("Mis reservas", lambda: booking_menu(user))]


def main():
    setup_logging()
    load_dotenv()
    try:
        create_db()
        crypto.check_key()
    except crypto.DataKeyError as error:
        print(error)
        return
    except Exception:  # noqa: BLE001
        logging.getLogger(__name__).exception("Database initialisation failed")
        print("No se pudo iniciar la base de datos. Revise la configuración (.env).")
        return
    user = None
    try:
        while True:
            if user is None:
                option = _guest_menu()
                if option in (None, "0"):
                    break
                if option == "1":
                    user = safe_log_in()
                else:
                    safe_register()
                continue
            options = _session_options(user)
            print(f"\n=== MENÚ PRINCIPAL ({ROLE_LABELS[user.role]}: {user.name}) ===")
            for number, (label, _) in enumerate(options, start=1):
                print(f"{number}. {label}")
            print(f"{len(options) + 1}. Cerrar sesión")
            print("0. Salir")
            valid = [str(n) for n in range(0, len(options) + 2)]
            choice = inputs.ask_option("Seleccione una opción", valid)
            if choice in (None, "0"):
                break
            if int(choice) == len(options) + 1:
                user = log_out(user)
            else:
                options[int(choice) - 1][1]()
    except (KeyboardInterrupt, EOFError):
        print()
    print("Hasta luego.")


if __name__ == "__main__":
    main()
