import os
import tempfile
import unittest

from cryptography.fernet import Fernet

from src.persistence import base_dao
from src.persistence.create_db import create_db
from src.services import destination_service
from src.services.errors import BusinessError


class DestinationServiceTestBase(unittest.TestCase):
    def setUp(self):
        fd, self.db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self._old_engine = os.environ.get("DB_ENGINE")
        os.environ["DB_ENGINE"] = "sqlite"  # las pruebas nunca deben tocar la base MySQL real
        self._old_db_path = os.environ.get("DB_PATH")
        os.environ["DB_PATH"] = self.db_path
        self._old_key = os.environ.get("DATA_KEY")
        os.environ["DATA_KEY"] = Fernet.generate_key().decode()
        create_db()

    def tearDown(self):
        if self._old_engine is None:
            os.environ.pop("DB_ENGINE", None)
        else:
            os.environ["DB_ENGINE"] = self._old_engine
        if self._old_db_path is None:
            os.environ.pop("DB_PATH", None)
        else:
            os.environ["DB_PATH"] = self._old_db_path
        if self._old_key is None:
            os.environ.pop("DATA_KEY", None)
        else:
            os.environ["DATA_KEY"] = self._old_key
        if os.path.exists(self.db_path):
            os.remove(self.db_path)


class DestinationServiceTest(DestinationServiceTestBase):
    def test_create_ok(self):
        destination = destination_service.create_destination("Cusco", "Perú", "Ciudad imperial")
        self.assertIsNotNone(destination.id)
        self.assertEqual(destination.name, "Cusco")
        self.assertEqual(destination.active, 1)

    def test_duplicate_name_country_rejected(self):
        destination_service.create_destination("Cusco", "Perú")
        with self.assertRaises(BusinessError):
            destination_service.create_destination("Cusco", "Perú")

    def test_list_only_active(self):
        keep = destination_service.create_destination("Cusco", "Perú")
        retired = destination_service.create_destination("Lima", "Perú")
        self._attach_to_package(retired.id)
        destination_service.delete_or_withdraw_destination(retired.id)
        active_ids = [d.id for d in destination_service.list_destinations(only_active=True)]
        all_ids = [d.id for d in destination_service.list_destinations(only_active=False)]
        self.assertEqual(active_ids, [keep.id])
        self.assertCountEqual(all_ids, [keep.id, retired.id])

    def test_withdraw_destination_with_packages(self):
        destination = destination_service.create_destination("Cusco", "Perú")
        self._attach_to_package(destination.id)
        result = destination_service.delete_or_withdraw_destination(destination.id)
        self.assertEqual(result, "withdrawn")
        stored = destination_service.get_destination(destination.id)  # still exists
        self.assertEqual(stored.active, 0)

    def test_delete_destination_without_packages(self):
        destination = destination_service.create_destination("Cusco", "Perú")
        result = destination_service.delete_or_withdraw_destination(destination.id)
        self.assertEqual(result, "deleted")
        with self.assertRaises(BusinessError):
            destination_service.get_destination(destination.id)

    def test_empty_fields_rejected(self):
        with self.assertRaises(BusinessError):
            destination_service.create_destination("", "Perú")
        with self.assertRaises(BusinessError):
            destination_service.create_destination("Cusco", "   ")

    def _attach_to_package(self, destination_id):
        """Support data: a package with one stage that uses the destination."""
        _, package_id = base_dao.execute_write(
            "INSERT INTO travel_package (name, description, active) VALUES (?, ?, 1)",
            (f"Paquete {destination_id}", ""),
        )
        base_dao.execute_write(
            "INSERT INTO package_stage (package_id, destination_id, position, cost) VALUES (?, ?, 1, 100)",
            (package_id, destination_id),
        )


if __name__ == "__main__":
    unittest.main()
