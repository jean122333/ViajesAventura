"""Encryption at rest for sensitive columns (passenger document). Fernet = AES-128-CBC + HMAC.
The key lives only in .env (DATA_KEY); without it the stored data cannot be read."""
import os

from cryptography.fernet import Fernet, InvalidToken
from dotenv import load_dotenv


class DataKeyError(RuntimeError):
    """DATA_KEY is missing or malformed."""


def _fernet():
    load_dotenv()  # does not override variables already set in the environment
    key = os.getenv("DATA_KEY", "")
    try:
        return Fernet(key.encode("utf-8"))
    except (ValueError, TypeError):
        raise DataKeyError("Falta DATA_KEY válida en .env (ver README).") from None


def check_key():
    """Fail early (at start-up) if the key is not usable."""
    _fernet()


def encrypt(text):
    return _fernet().encrypt(text.encode("utf-8")).decode("utf-8")


def decrypt(token):
    try:
        return _fernet().decrypt(token.encode("utf-8")).decode("utf-8")
    except InvalidToken:
        raise DataKeyError("No se pudo descifrar el dato: DATA_KEY incorrecta o dato alterado.") from None
