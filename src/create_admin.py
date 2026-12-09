"""Create the first administrator: python -m src.create_admin
Credentials are typed at the prompt; nothing is hard-coded or stored in files."""
from dotenv import load_dotenv

from src.menus import inputs
from src.persistence.create_db import create_db
from src.services import authentication
from src.services.errors import BusinessError


def main():
    load_dotenv()
    create_db()
    name = inputs.ask_text("Nombre del administrador", min_length=2, max_length=60)
    email = inputs.ask_text("Correo", min_length=5, max_length=100) if name else None
    password = (
        inputs.ask_password(
            "Contraseña (mayús, minús, número y símbolo)",
            min_length=10,
            max_length=64,
        )
        if email
        else None
    )
    if not password:
        print("Operación cancelada.")
        return
    try:
        authentication.register(name, email, password, role="admin")
        print("Administrador creado.")
    except BusinessError as error:
        print(f"Aviso: {error}")


if __name__ == "__main__":
    main()
