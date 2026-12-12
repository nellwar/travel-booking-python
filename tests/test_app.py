"""End-to-end tests: scripted keyboard input drives the real menus."""

import io
import unittest
from contextlib import redirect_stdout
from datetime import date, timedelta
from unittest.mock import patch

from base import DataTestCase

from travel import accounts, app, bookings, catalog

FUTURE = (date.today() + timedelta(days=5)).isoformat()


def run_session(*answers: str) -> str:
    """Run the app with the given keyboard answers and return everything it printed."""
    output = io.StringIO()
    with patch("builtins.input", side_effect=list(answers)), redirect_stdout(output):
        with unittest.TestCase().assertRaises(SystemExit):
            app.main()
    return output.getvalue()


class SessionTests(DataTestCase):
    def test_traveller_books_and_provider_sees_it(self):
        text = run_session(
            "4", "traveler1", "Travel123@",       # traveller login
            "1", "1", "1", "2", FUTURE, "1", "y",  # hotels -> make booking: hotel 1, 2 rooms, date, 12 PM, confirm
            "2", "B0001",                          # view the booking
            "4", "6", "5",                         # back, logout, exit
        )
        self.assertIn("Booking successful", text)
        self.assertIn("Total Amount: $200", text)
        self.assertIn("Customer: Sample Traveler", text)
        text = run_session("2", "user1", "Admin123@", "5", "1", "3", "6", "5")
        self.assertIn("Booking Number: B0001", text)

    def test_admin_blocks_a_traveller(self):
        text = run_session("1", "admin1", "Admin123@", "1", "1", "traveler1", "3", "4")
        self.assertIn("traveler1 has been blocked.", text)
        text = run_session("4", "traveler1", "Travel123@", "0", "5")
        self.assertIn("blocked by the administrator", text)

    def test_three_failed_staff_logins_return_to_main_menu(self):
        text = run_session("1", "admin1", "wrongpass1", "admin1", "wrongpass2", "admin1", "wrongpass3", "5")
        self.assertEqual(text.count("Failed: wrong user name or password."), 3)
        self.assertIn("Login failed.", text)

    def test_guest_signs_up_then_logs_in(self):
        text = run_session(
            "3", "5", "newuser", "Password1", "Password1", "New User", "25", "Yemeni", "Malaysia",
            "6", "newuser", "Password1", "6", "7", "5",
        )
        self.assertIn("Signed up successfully", text)
        self.assertIn("Welcome, New User!", text)
        self.assertIsNotNone(accounts.find_user("newuser"))

    def test_provider_adds_updates_and_deletes_an_offer(self):
        service = catalog.SERVICES["hotels"]
        run_session(
            "2", "user1", "Admin123@",
            "1", "1", "Rotana", "7", "80", "n",   # add
            "3", "2", "2", "85",                   # update price of line 2
            "5", "6", "5",                         # go back, logout, exit
        )
        self.assertEqual(catalog.list_offers(service)[1].price, 85)
        run_session("2", "user1", "Admin123@", "1", "2", "2", "5", "6", "5")
        self.assertEqual(len(catalog.list_offers(service)), 1)

    def test_invalid_menu_choice_is_reported(self):
        self.assertIn("invalid choice", run_session("9", "5"))
        self.assertEqual(bookings.all_bookings(), [])


if __name__ == "__main__":
    unittest.main()


