"""User DAO. SQL only here."""
from src.domain.user import User
from src.persistence import base_dao

_COLUMNS = "id, name, email, password_hash, role"


def _to_user(row):
    return User(row["id"], row["name"], row["email"], row["password_hash"], row["role"])


class UserDAO:
    @staticmethod
    def create(user):
        _, new_id = base_dao.execute_write(
            "INSERT INTO user_account (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
            (user.name, user.email, user.password_hash, user.role),
        )
        return new_id

    @staticmethod
    def get(user_id):
        row = base_dao.query(
            f"SELECT {_COLUMNS} FROM user_account WHERE id = ?", (user_id,), one=True
        )
        return _to_user(row) if row else None

    @staticmethod
    def get_by_email(email):
        row = base_dao.query(
            f"SELECT {_COLUMNS} FROM user_account WHERE email = ?", (email,), one=True
        )
        return _to_user(row) if row else None
