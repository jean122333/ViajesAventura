"""Register / log in / log out. Calls only authentication and inputs."""
from src.menus import inputs
from src.menus.common import run_safely
from src.services import authentication


def register_user():
    """Public registration always creates a 'customer' account."""
    print("\n--- Registro ---")
    name = inputs.ask_text("Nombre")
    if name is None:
        return
    email = inputs.ask_text("Correo")
    if email is None:
        return
    password = inputs.ask_password("Contraseña (mínimo 8 caracteres, con letras y números)")
    if password is None:
        return
    repeated = inputs.ask_password("Repita la contraseña")
    if repeated is None:
        return
    if password != repeated:
        print("Las contraseñas no coinciden.")
        return
    authentication.register(name, email, password)
    print("Cuenta creada. Ya puede iniciar sesión.")


def log_in():
    """Return the user in session, or None."""
    print("\n--- Iniciar sesión ---")
    email = inputs.ask_text("Correo")
    if email is None:
        return None
    password = inputs.ask_password("Contraseña")
    if password is None:
        return None
    user = authentication.log_in(email, password)
    print(f"Bienvenido/a, {user.name}.")
    return user


def log_out(user):
    """Close the session; always returns None."""
    if user is not None:
        print(f"Sesión cerrada. Hasta pronto, {user.name}.")
    return None


def safe_register():
    run_safely(register_user)


def safe_log_in():
    return run_safely(log_in)
