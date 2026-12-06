"""Console input helpers. Retry until valid; EOF / Ctrl+C return None (= cancelled).
No SQL, no business logic. Prompts are shown to the user in Spanish."""
import getpass


def _read(message):
    try:
        return input(message)
    except (EOFError, KeyboardInterrupt):
        print()
        return None


def ask_text(message, required=True):
    while True:
        raw = _read(f"{message}: ")
        if raw is None:
            return None
        value = raw.strip()
        if value or not required:
            return value
        print("Este campo es obligatorio.")


def ask_int(message, minimum=None, maximum=None):
    while True:
        raw = _read(f"{message}: ")
        if raw is None:
            return None
        try:
            value = int(raw.strip())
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


def ask_password(message):
    """Read a password without echo. Returns None on EOF / Ctrl+C."""
    try:
        return getpass.getpass(f"{message}: ")
    except (EOFError, KeyboardInterrupt):
        print()
        return None


if __name__ == "__main__":  # 3 usage examples
    name = ask_text("Nombre")                              # 1) required text
    age = ask_int("Edad", minimum=0, maximum=120)          # 2) bounded integer
    choice = ask_option("Elija 1, 2 o 0", ["1", "2", "0"])  # 3) option (also: ask_yes_no)
    print(name, age, choice, ask_yes_no("¿Continuar?"))
