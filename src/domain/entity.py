"""Abstract base of every domain class: validated attributes + shared contract."""
import math
from abc import ABC, abstractmethod


def require_text(value, label, max_length, required=True, min_length=None):
    """Return the stripped text or raise ValueError (message shown to the user, in Spanish)."""
    text = (value or "").strip() if isinstance(value, str) or value is None else None
    if text is None:
        raise ValueError(f"{label} no es válido.")
    if required and not text:
        raise ValueError(f"{label} no puede estar vacío.")
    if text and min_length is not None and len(text) < min_length:
        raise ValueError(f"{label} debe tener al menos {min_length} caracteres.")
    if len(text) > max_length:
        raise ValueError(f"{label} no puede superar {max_length} caracteres.")
    if any(ord(ch) < 32 for ch in text):
        raise ValueError(f"{label} contiene caracteres no permitidos.")
    return text


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


class Field:
    """Encapsulated attribute: stored in `_name` and checked by `check` on every assignment."""

    def __init__(self, check):
        self.check = check

    def __set_name__(self, owner, name):
        self.private = "_" + name

    def __get__(self, obj, owner=None):
        return self if obj is None else getattr(obj, self.private)

    def __set__(self, obj, value):
        setattr(obj, self.private, self.check(value))


def text_field(label, max_length, required=True, min_length=None):
    return Field(lambda value: require_text(value, label, max_length, required, min_length))


class Entity(ABC):
    """Every domain object knows how to validate itself (polymorphic validate())."""

    def _revalidate(self):
        """Run every Field check again (a modified object is checked as a whole)."""
        for name, attr in vars(type(self)).items():
            if isinstance(attr, Field):
                setattr(self, name, getattr(self, name))

    @abstractmethod
    def validate(self):
        """Raise ValueError if the object breaks a domain rule."""

    def __eq__(self, other):
        return type(self) is type(other) and vars(self) == vars(other)

    __hash__ = None

    def __repr__(self):
        values = ", ".join(f"{k.lstrip('_')}={v!r}" for k, v in vars(self).items() if k != "_password_hash")
        return f"{type(self).__name__}({values})"
