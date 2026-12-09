"""Registration and login with bcrypt. Plain passwords are never stored or logged."""
import re
import time

import bcrypt

from src.domain.user import User
from src.persistence.user_dao import UserDAO
from src.services.errors import BusinessError
from src.services.validation import build

MIN_PASSWORD_LENGTH = 10
MAX_PASSWORD_LENGTH = 64
MAX_PASSWORD_BYTES = 72  # bcrypt rejects anything longer
MAX_FAILED_ATTEMPTS = 5
LOCK_SECONDS = 300
_INVALID_LOGIN = "Correo o contraseña incorrectos."
_dummy_hash = None
_failures = {}  # email -> (failed_count, locked_until_monotonic)


def _hash(password):
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def _normalize_email(email):
    return (email or "").strip().lower()


def _check_password_rules(password):
    if len(password) < MIN_PASSWORD_LENGTH:
        raise BusinessError(f"La contraseña debe tener al menos {MIN_PASSWORD_LENGTH} caracteres.")
    if len(password) > MAX_PASSWORD_LENGTH or len(password.encode("utf-8")) > MAX_PASSWORD_BYTES:
        raise BusinessError(f"La contraseña no puede superar {MAX_PASSWORD_LENGTH} caracteres.")
    if not re.search(r"[A-Z]", password):
        raise BusinessError("La contraseña debe incluir al menos una letra mayúscula.")
    if not re.search(r"[a-z]", password):
        raise BusinessError("La contraseña debe incluir al menos una letra minúscula.")
    if not re.search(r"\d", password):
        raise BusinessError("La contraseña debe incluir al menos un número.")
    if not re.search(r"[^A-Za-z0-9\s]", password):
        raise BusinessError("La contraseña debe incluir al menos un símbolo especial (ej. !@#$%&*).")


def register(name, email, password, role="customer"):
    email = _normalize_email(email)
    password = password or ""
    user = build(User, None, name, email, "pending", role)  # validates name, email, role
    _check_password_rules(password)
    if UserDAO.get_by_email(user.email) is not None:
        raise BusinessError("Ya existe una cuenta con ese correo.")
    user.password_hash = _hash(password)
    user.id = UserDAO.create(user)
    return user


def _check_not_locked(email):
    _, locked_until = _failures.get(email, (0, 0.0))
    if locked_until > time.monotonic():
        raise BusinessError("Demasiados intentos fallidos. Espere unos minutos e intente de nuevo.")
    if locked_until:  # the lock has expired: start counting again
        _failures.pop(email, None)


def _register_failure(email):
    count, _ = _failures.get(email, (0, 0.0))
    count += 1
    locked_until = time.monotonic() + LOCK_SECONDS if count >= MAX_FAILED_ATTEMPTS else 0.0
    _failures[email] = (count, locked_until)


def log_in(email, password):
    """Return the User or raise BusinessError with a generic message."""
    global _dummy_hash
    email = _normalize_email(email)
    password = password or ""
    _check_not_locked(email)
    user = UserDAO.get_by_email(email)
    if user is None:
        # Spend similar time as a real check so the response does not reveal if the email exists.
        if _dummy_hash is None:
            _dummy_hash = _hash("Dummy-Password1!")
        bcrypt.checkpw(b"x", _dummy_hash.encode("utf-8"))
        _register_failure(email)
        raise BusinessError(_INVALID_LOGIN)
    try:
        ok = bcrypt.checkpw(password.encode("utf-8"), user.password_hash.encode("utf-8"))
    except ValueError:  # e.g. password longer than 72 bytes
        ok = False
    if not ok:
        _register_failure(email)
        raise BusinessError(_INVALID_LOGIN)
    _failures.pop(email, None)
    return user
