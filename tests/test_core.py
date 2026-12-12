import unittest
from datetime import date, timedelta

from base import DataTestCase  # noqa: F401  (also puts the project on sys.path)

from travel import accounts, admin_data, bookings, catalog
from travel.storage import LineStore

HOTELS = catalog.SERVICES["hotels"]
FUTURE = (date.today() + timedelta(days=10)).isoformat()


class StorageTests(DataTestCase):
    def test_delete_replace_and_bounds(self):
        store = LineStore("notes.txt")
        for text in ("a", "b", "c"):
            store.append(text)
        self.assertEqual(store.delete(2), "b")
        store.replace(2, "z")
        self.assertEqual(store.read(), ["a", "z"])
        with self.assertRaises(IndexError):
            store.delete(0)
        with self.assertRaises(IndexError):
            store.get(3)


class CatalogTests(DataTestCase):
    def test_add_update_delete(self):
        catalog.add_offer(HOTELS, "Rotana", 4, 90)
        self.assertEqual(len(catalog.list_offers(HOTELS)), 2)
        updated = catalog.update_offer(HOTELS, 2, "Price", "95")
        self.assertEqual(updated.price, 95)
        catalog.update_offer(HOTELS, 2, "Name", "Rotana Plus")
        self.assertEqual(catalog.delete_offer(HOTELS, 2).name, "Rotana Plus")
        self.assertEqual(len(catalog.list_offers(HOTELS)), 1)

    def test_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            catalog.add_offer(HOTELS, "Bad, Name", 1, 1)
        with self.assertRaises(ValueError):
            catalog.update_offer(HOTELS, 1, "Price", "abc")
        with self.assertRaises(ValueError):
            catalog.update_offer(HOTELS, 1, "Price", "-5")

    def test_describe_lists_numbered_lines(self):
        self.assertIn("1. Hilton Riyadh, Rooms available: 5, Price: 100", catalog.describe(HOTELS))


class AccountTests(DataTestCase):
    def test_password_hashing(self):
        stored = accounts.hash_password("Secret123")
        self.assertNotIn("Secret123", stored)
        self.assertTrue(accounts.verify_password("Secret123", stored))
        self.assertFalse(accounts.verify_password("secret123", stored))

    def test_staff_login_rules(self):
        self.assertTrue(accounts.staff_login("admins.txt", "admin1", "Admin123@"))
        self.assertFalse(accounts.staff_login("admins.txt", "admin1", "wrong-pass"))
        self.assertFalse(accounts.staff_login("admins.txt", "adm", "Admin123@"))
        self.assertFalse(accounts.staff_login("admins.txt", "admin1", "short"))

    def test_sign_up_validation(self):
        with self.assertRaises(ValueError):
            accounts.sign_up("newuser", "Password1", "Password2", "N", "20", "X", "Y")
        with self.assertRaises(ValueError):
            accounts.sign_up("newuser", "short", "short", "N", "20", "X", "Y")
        with self.assertRaises(ValueError):
            accounts.sign_up("traveler1", "Password1", "Password1", "N", "20", "X", "Y")
        with self.assertRaises(ValueError):
            accounts.sign_up("newuser", "Password1", "Password1", "N", "abc", "X", "Y")
        user = accounts.sign_up("newuser", "Password1", "Password1", "New User", "20", "Saudi", "KSA")
        self.assertEqual(accounts.traveller_login("newuser", "Password1"), user)

    def test_blocked_traveller_cannot_log_in(self):
        accounts.block_traveller("traveler1")
        with self.assertRaises(ValueError):
            accounts.traveller_login("traveler1", "Travel123@")
        with self.assertRaises(ValueError):
            accounts.block_traveller("nobody")

    def test_update_profile(self):
        user = accounts.find_user("traveler1")
        user = accounts.update_profile(user, "country", "Egypt")
        user = accounts.update_profile(user, "username", "traveler2")
        self.assertEqual(accounts.find_user("traveler2").country, "Egypt")
        self.assertIsNone(accounts.find_user("traveler1"))
        accounts.update_profile(user, "password", "NewPassword1")
        self.assertEqual(accounts.traveller_login("traveler2", "NewPassword1").username, "traveler2")


class BookingTests(DataTestCase):
    def test_make_view_cancel_restores_stock(self):
        booking = bookings.make_booking(HOTELS, 1, "Sam", 2, FUTURE, "2")
        self.assertEqual((booking.number, booking.total, booking.time), ("B0001", 200, "9 PM"))
        self.assertEqual(catalog.list_offers(HOTELS)[0].available, 3)
        self.assertEqual(bookings.find_booking("b0001").customer, "Sam")
        bookings.cancel_booking("B0001")
        self.assertEqual(catalog.list_offers(HOTELS)[0].available, 5)
        self.assertIsNone(bookings.find_booking("B0001"))

    def test_numbers_increase(self):
        bookings.make_booking(HOTELS, 1, "A", 1, FUTURE, "1")
        self.assertEqual(bookings.make_booking(HOTELS, 1, "B", 1, FUTURE, "3").number, "B0002")

    def test_rejects_invalid_bookings(self):
        for args in ((9, "A", 1, FUTURE, "1"), (1, "A", 99, FUTURE, "1"), (1, "A", 0, FUTURE, "1"),
                     (1, "A", 1, FUTURE, "7"), (1, "A", 1, "2000-01-01", "1"), (1, "A", 1, "tomorrow", "1")):
            with self.assertRaises(ValueError):
                bookings.make_booking(HOTELS, *args)
        with self.assertRaises(ValueError):
            bookings.cancel_booking("B9999")

    def test_booking_line_round_trip(self):
        booking = bookings.make_booking(HOTELS, 1, "Sam", 1, FUTURE, "1")
        self.assertEqual(bookings.Booking.from_line(booking.to_line()), booking)


class AdminDataTests(DataTestCase):
    def test_merchants_and_promotions(self):
        admin_data.add_merchant("Qatar Airways")
        with self.assertRaises(ValueError):
            admin_data.add_merchant("qatar airways")
        admin_data.remove_merchant("FLY DUBAI")
        self.assertEqual(admin_data.merchants(), ["Qatar Airways"])
        with self.assertRaises(ValueError):
            admin_data.remove_merchant("Nobody")
        admin_data.add_promotion("Summer sale, 20% off")
        self.assertEqual(admin_data.latest_promotion(), "Summer sale, 20% off")


if __name__ == "__main__":
    unittest.main()
