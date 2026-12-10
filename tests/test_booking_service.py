import unittest

from src.domain.user import User
from src.persistence.user_dao import UserDAO
from src.services import booking_service, destination_service, package_service
from src.services.errors import BusinessError
from tests.test_destination_service import DestinationServiceTestBase


class BookingServiceTest(DestinationServiceTestBase):
    def setUp(self):
        super().setUp()
        cusco = destination_service.create_destination("Cusco", "Perú")
        lima = destination_service.create_destination("Lima", "Perú")
        package = package_service.create_package("Perú esencial")
        package_service.add_stage(package.id, cusco.id, 1, 100000)
        package_service.add_stage(package.id, lima.id, 2, 50000)
        self.departure = package_service.define_departure(
            package.id, "2027-03-01", "2027-03-10", 450000, 3
        )
        self.package = package
        self.ana = self._user("ana@example.com")
        self.pedro = self._user("pedro@example.com")
        self.luis = self._user("luis@example.com")

    def _user(self, email):
        user = User(None, email.split("@")[0], email, "not-a-real-hash", "customer")
        user.id = UserDAO.create(user)
        return user

    @staticmethod
    def _passengers(prefix, count):
        return [{"name": f"{prefix} {i}", "document": f"DOC-{prefix}-{i}"} for i in range(1, count + 1)]

    def test_mini_challenge_three_seats(self):
        dep = self.departure.id
        ana = booking_service.book(self.ana.id, dep, self._passengers("A", 2))
        self.assertEqual(ana.status, "confirmed")
        self.assertEqual(package_service.available_seats(dep), 1)

        pedro = booking_service.book(self.pedro.id, dep, self._passengers("P", 2))
        self.assertEqual(pedro.status, "rejected")
        self.assertEqual(package_service.available_seats(dep), 1)

        luis = booking_service.book(self.luis.id, dep, self._passengers("L", 1))
        self.assertEqual(luis.status, "confirmed")
        self.assertEqual(package_service.available_seats(dep), 0)

    def test_unit_price_comes_from_departure(self):
        booking = booking_service.book(self.ana.id, self.departure.id, self._passengers("A", 1))
        self.assertEqual(booking.unit_price, 450000)

    def test_package_with_one_stage_is_not_offerable(self):
        solo = package_service.create_package("Solo una etapa")
        cusco = destination_service.list_destinations()[0]
        package_service.add_stage(solo.id, cusco.id, 1, 1000)
        departure = package_service.define_departure(solo.id, "2027-04-01", "2027-04-05", 1000, 5)
        self.assertFalse(package_service.is_offerable(solo.id))
        with self.assertRaises(BusinessError):
            booking_service.book(self.ana.id, departure.id, self._passengers("A", 1))

    def test_itinerary_locked_after_booking(self):
        booking_service.book(self.ana.id, self.departure.id, self._passengers("A", 1))
        extra = destination_service.create_destination("Arequipa", "Perú")
        with self.assertRaises(BusinessError):
            package_service.add_stage(self.package.id, extra.id, 3, 1000)

    def test_package_cost_is_sum_of_stages(self):
        self.assertEqual(package_service.package_cost(self.package.id), 150000)

    def test_duplicate_document_in_booking_rejected(self):
        passengers = [{"name": "Ana", "document": "DOC-001"}, {"name": "Beto", "document": "DOC-001"}]
        with self.assertRaises(BusinessError):
            booking_service.book(self.ana.id, self.departure.id, passengers)

    def test_failed_validation_leaves_no_booking(self):
        with self.assertRaises(BusinessError):
            booking_service.book(self.ana.id, self.departure.id, [])
        self.assertEqual(booking_service.list_by_user(self.ana.id), [])

    def test_more_than_max_passengers_rejected(self):
        too_many = self._passengers("X", booking_service.MAX_PASSENGERS + 1)
        with self.assertRaises(BusinessError):
            booking_service.book(self.ana.id, self.departure.id, too_many)

    def test_user_sees_only_own_booking_detail(self):
        booking = booking_service.book(self.ana.id, self.departure.id, self._passengers("A", 2))
        _, passengers = booking_service.get_user_booking(self.ana.id, booking.id)
        self.assertEqual(len(passengers), 2)
        with self.assertRaises(BusinessError):
            booking_service.get_user_booking(self.pedro.id, booking.id)

    def test_destination_withdrawn_when_in_package(self):
        cusco = destination_service.list_destinations()[0]
        self.assertEqual(destination_service.delete_or_withdraw_destination(cusco.id), "withdrawn")
        self.assertEqual(destination_service.get_destination(cusco.id).active, 0)

    def test_passenger_document_is_encrypted_at_rest(self):
        from src.persistence import base_dao
        booking_service.book(self.ana.id, self.departure.id, [{"name": "Ana", "document": "12.345.678-9"}])
        stored = base_dao.query("SELECT document FROM passenger")[0]["document"]
        self.assertNotIn("12.345.678-9", stored)
        _, passengers = booking_service.get_user_booking(self.ana.id, 1)
        self.assertEqual(passengers[0].document, "12.345.678-9")


if __name__ == "__main__":
    unittest.main()
