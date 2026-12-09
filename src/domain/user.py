import re

from src.domain.entity import Entity, Field, text_field, require_text

VALID_ROLES = ("admin", "customer")
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(\.[A-Za-z0-9\-]+)+$")


def _email(value):
    email = require_text(value, "El correo", 100, min_length=5)
    if not EMAIL_RE.match(email):
        raise ValueError("El correo no es válido.")
    return email


def _password_hash(value):
    if not isinstance(value, str) or not value:
        raise ValueError("Falta la contraseña cifrada.")
    return value


def _role(value):
    if value not in VALID_ROLES:
        raise ValueError("Rol inválido.")
    return value


class User(Entity):
    name = text_field("El nombre", 60, min_length=2)
    email = Field(_email)
    password_hash = Field(_password_hash)
    role = Field(_role)  # 'admin' | 'customer'

    def __init__(self, id, name, email, password_hash, role):
        self.id = id
        self.name = name
        self.email = email
        self.password_hash = password_hash
        self.role = role

    def validate(self):
        self._revalidate()
