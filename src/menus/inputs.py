"""Console input helpers. Retry until valid; EOF / Ctrl+C return None (= cancelled).
No SQL, no business logic. Prompts are shown to the user in Spanish."""
import getpass
import os
import sys


def _read(message):
    try:
        return input(message)
    except (EOFError, KeyboardInterrupt):
        print()
        return None


def clear_screen():
    """Limpia la consola (solo si hay una terminal real)."""
    if sys.stdout.isatty():
        os.system("cls" if os.name == "nt" else "clear")


def pause(message="\nPresione Enter para continuar..."):
    """Deja leer el resultado; al presionar Enter se limpia la pantalla."""
    _read(message)
    clear_screen()


def ask_text(message, required=True, min_length=None, max_length=100):
    hint = f" (máx. {max_length} car.)" if max_length else ""
    while True:
        raw = _read(f"{message}{hint}: ")
        if raw is None:
            return None
        value = raw.strip()
        if not value:
            if not required:
                return value
            print("Este campo es obligatorio.")
            continue
        if min_length is not None and len(value) < min_length:
            print(f"Debe ingresar al menos {min_length} caracteres.")
            continue
        if max_length is not None and len(value) > max_length:
            print(f"No puede superar {max_length} caracteres (ingresaste {len(value)}).")
            continue
        return value


def ask_int(message, minimum=None, maximum=None):
    while True:
        raw = _read(f"{message}: ")
        if raw is None:
            return None
        stripped = raw.strip()
        if len(stripped) > 12:
            print("Número demasiado largo.")
            continue
        try:
            value = int(stripped)
        except ValueError:
            print("Debe ingresar un número entero válido.")
            continue
        if minimum is not None and value < minimum:
            print(f"El valor debe ser mayor o igual a {minimum}.")
        elif maximum is not None and value > maximum:
            print(f"El valor debe ser menor o igual a {maximum}.")
        else:
            return value


def ask_yes_no(message):
    while True:
        raw = _read(f"{message} (s/n): ")
        if raw is None:
            return None
        answer = raw.strip().lower()
        if answer in ("s", "si", "sí"):
            return True
        if answer in ("n", "no"):
            return False
        print("Responda 's' o 'n'.")


def ask_option(message, options):
    """options: list of valid values (compared as text). Returns the matching option."""
    valid = {str(option).strip().lower(): option for option in options}
    while True:
        raw = _read(f"{message}: ")
        if raw is None:
            return None
        key = raw.strip().lower()
        if key in valid:
            return valid[key]
        print("Opción no válida.")


def ask_password(message, min_length=10, max_length=64):
    """Read a password without echo and enforce length bounds. Returns None on EOF / Ctrl+C."""
    while True:
        try:
            raw = getpass.getpass(f"{message} ({min_length}-{max_length} car.): ")
        except (EOFError, KeyboardInterrupt):
            print()
            return None
        if not raw:
            print("Este campo es obligatorio.")
            continue
        if min_length is not None and len(raw) < min_length:
            print(f"La contraseña debe tener al menos {min_length} caracteres.")
            continue
        if max_length is not None and len(raw) > max_length:
            print(f"La contraseña no puede superar {max_length} caracteres (ingresaste {len(raw)}).")
            continue
        return raw


if __name__ == "__main__":  # 3 usage examples
    name = ask_text("Nombre", min_length=2, max_length=60)
    age = ask_int("Edad", minimum=0, maximum=120)
    choice = ask_option("Elija 1, 2 o 0", ["1", "2", "0"])
    print(name, age, choice, ask_yes_no("¿Continuar?"))
