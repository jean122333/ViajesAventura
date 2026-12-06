import unittest

from src.domain.booking import Booking
from src.domain.destination import Destination
from src.domain.entity import Entity
from src.domain.package_departure import PackageDeparture
from src.domain.passenger import Passenger
from src.domain.user import User


class DomainTest(unittest.TestCase):
    def test_every_entity_is_a_subclass_of_entity(self):
        for cls in (Destination, User, Passenger, Booking, PackageDeparture):
            self.assertTrue(issubclass(cls, Entity))

    def test_entity_is_abstract(self):
        with self.assertRaises(TypeError):
            Entity()

    def test_setter_rejects_invalid_value(self):
        destination = Destination(None, "Cusco", "Perú")
        with self.assertRaises(ValueError):
            destination.name = "   "
        self.assertEqual(destination.name, "Cusco")

    def test_setter_normalizes_text(self):
        self.assertEqual(Destination(None, "  Lima ", "Perú").name, "Lima")

    def test_departure_end_before_start_rejected(self):
        departure = PackageDeparture(None, 1, "2027-03-10", "2027-03-01", 1000, 5)
        with self.assertRaises(ValueError):
            departure.validate()

    def test_bad_inputs_in_every_class(self):
        with self.assertRaises(ValueError):
            User(None, "Ana", "no-es-correo", "hash", "customer")
        with self.assertRaises(ValueError):
            User(None, "Ana", "ana@example.com", "hash", "root")
        with self.assertRaises(ValueError):
            Passenger(None, 1, "Ana", "x")
        with self.assertRaises(ValueError):
            Booking(None, 1, 1, 100, 0, "confirmed")
        with self.assertRaises(ValueError):
            PackageDeparture(None, 1, "2027-02-30", "2027-03-01", 100, 5)
        with self.assertRaises(ValueError):
            PackageDeparture(None, 1, "2027-03-01", "2027-03-02", float("nan"), 5)

    def test_repr_hides_password_hash(self):
        user = User(1, "Ana", "ana@example.com", "secret-hash", "customer")
        self.assertNotIn("secret-hash", repr(user))


if __name__ == "__main__":
    unittest.main()
