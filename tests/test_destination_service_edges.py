import unittest

from src.services import destination_service
from src.services.errors import BusinessError
from tests.test_destination_service import DestinationServiceTestBase


class DestinationServiceEdgesTest(DestinationServiceTestBase):
    def test_name_with_spaces_and_uppercase(self):
        created = destination_service.create_destination("  CUSCO  ", "  Perú ")
        self.assertEqual(created.name, "CUSCO")  # stripped, case kept as typed
        self.assertEqual(created.country, "Perú")
        with self.assertRaises(BusinessError):  # same destination, other case/spaces
            destination_service.create_destination(" cusco", "perú  ")

    def test_modify_to_duplicate_rejected(self):
        destination_service.create_destination("Cusco", "Perú")
        other = destination_service.create_destination("Lima", "Perú")
        with self.assertRaises(BusinessError):
            destination_service.modify_destination(other.id, "Cusco", "Perú")

    def test_modify_keeping_own_name_ok(self):
        own = destination_service.create_destination("Cusco", "Perú")
        updated = destination_service.modify_destination(own.id, "Cusco", "Perú", "Nueva descripción")
        self.assertEqual(updated.description, "Nueva descripción")

    def test_get_nonexistent_id(self):
        with self.assertRaises(BusinessError):
            destination_service.get_destination(999)

    def test_modify_nonexistent_id(self):
        with self.assertRaises(BusinessError):
            destination_service.modify_destination(999, "Cusco", "Perú")

    def test_withdraw_or_delete_nonexistent_id(self):
        with self.assertRaises(BusinessError):
            destination_service.delete_or_withdraw_destination(999)


if __name__ == "__main__":
    unittest.main()
