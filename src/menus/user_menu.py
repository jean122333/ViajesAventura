"""Register / log in / log out. Calls only authentication and inputs."""
from src.menus import inputs
from src.menus.common import run_action
from src.services import authentication


def register_user():
    """Public registration always creates a 'customer' account."""
    print("\n--- Registro ---")
    name = inputs.ask_text("Nombre", min_length=2, max_length=60)
    if name is None:
        return
    email = inputs.ask_text("Correo", min_length=5, max_length=100)
    if email is None:
        return
    password = inputs.ask_password(
        "Contraseña (mayús, minús, número y símbolo)",
        min_length=10,
        max_length=64,
    )
    if password is None:
        return
    repeated = inputs.ask_password("Repita la contraseña", min_length=10, max_length=64)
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
    email = inputs.ask_text("Correo", min_length=5, max_length=100)
    if email is None:
        return None
    password = inputs.ask_password("Contraseña", min_length=1, max_length=64)
    if password is None:
        return None
    user = authentication.log_in(email, password)
    print(f"Bienvenido/a, {user.name}.")
    return user


def log_out(user):
    """Close the session; always returns None."""
    if user is not None:
        print(f"Sesión cerrada. Hasta pronto, {user.name}.")
        inputs.pause()
    return None


def safe_register():
    run_action(register_user)


def safe_log_in():
    return run_action(log_in)
