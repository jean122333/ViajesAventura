import unittest
from unittest import mock

from src.persistence.user_dao import UserDAO
from src.services import authentication
from src.services.errors import BusinessError
from tests.test_destination_service import DestinationServiceTestBase


class AuthenticationTest(DestinationServiceTestBase):
    def setUp(self):
        super().setUp()
        authentication._failures.clear()

    def test_register_hashes_password(self):
        user = authentication.register("Ana", "Ana@Mail.cl", "Clave-12345")
        stored = UserDAO.get_by_email("ana@mail.cl")
        self.assertEqual(stored.role, "customer")
        self.assertNotEqual(stored.password_hash, "Clave-12345")
        self.assertNotIn("Clave-12345", stored.password_hash)
        self.assertEqual(user.id, stored.id)

    def test_duplicate_email_rejected(self):
        authentication.register("Ana", "ana@mail.cl", "Clave-12345")
        with self.assertRaises(BusinessError):
            authentication.register("Otra", "ANA@mail.cl", "Clave-12345")

    def test_invalid_data_rejected(self):
        for name, email, password in [
            ("", "a@b.cl", "Clave-12345"),
            ("Ana", "no-es-correo", "Clave-12345"),
            ("Ana", "a@b.cl", "Corta-1A"),          # menos de 10 caracteres
            ("Ana", "a@b.cl", "sololetras"),
            ("Ana", "a@b.cl", "1234567890"),
            ("Ana", "a@b.cl", "Clave12345"),        # sin símbolo
            ("Ana", "a@b.cl", "clave-12345"),       # sin mayúscula
            ("Ana", "a@b.cl", "CLAVE-12345"),       # sin minúscula
            ("Ana", "a@b.cl", "Clave-Larga"),       # sin número
            ("Ana", "a@b.cl", "Aa-1" * 20),         # más de 64 caracteres
        ]:
            with self.subTest(email=email, password=password[:6]):
                with self.assertRaises(BusinessError):
                    authentication.register(name, email, password)

    def test_login_ok(self):
        authentication.register("Ana", "ana@mail.cl", "Clave-12345")
        self.assertEqual(authentication.log_in("ANA@mail.cl", "Clave-12345").name, "Ana")

    def test_login_failures_share_one_message(self):
        authentication.register("Ana", "ana@mail.cl", "Clave-12345")
        with self.assertRaises(BusinessError) as wrong:
            authentication.log_in("ana@mail.cl", "Clave-Mala1")
        with self.assertRaises(BusinessError) as unknown:
            authentication.log_in("nadie@mail.cl", "Clave-12345")
        self.assertEqual(str(wrong.exception), str(unknown.exception))

    def test_lock_after_repeated_failures(self):
        authentication.register("Ana", "ana@mail.cl", "Clave-12345")
        for _ in range(authentication.MAX_FAILED_ATTEMPTS):
            with self.assertRaises(BusinessError):
                authentication.log_in("ana@mail.cl", "Clave-Mala1")
        with self.assertRaises(BusinessError):  # even the right password is refused while locked
            authentication.log_in("ana@mail.cl", "Clave-12345")
        with mock.patch("src.services.authentication.time.monotonic", return_value=1e12):
            self.assertEqual(authentication.log_in("ana@mail.cl", "Clave-12345").name, "Ana")


if __name__ == "__main__":
    unittest.main()
