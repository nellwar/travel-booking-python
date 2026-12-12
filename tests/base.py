import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from travel.accounts import hash_password  # noqa: E402
from travel.storage import LineStore  # noqa: E402


class DataTestCase(unittest.TestCase):
    """Runs every test against a fresh temporary data folder."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        os.environ["TRAVEL_DATA_DIR"] = self._tmp.name
        LineStore("hotels.txt").write(["Hilton Riyadh, Rooms available: 5, Price: 100"])
        LineStore("flights.txt").write(["Saudi Airways RUH-DXB, Seats available: 3, Price: 200"])
        LineStore("admins.txt").write(["admin1," + hash_password("Admin123@")])
        LineStore("providers.txt").write(["user1," + hash_password("Admin123@")])
        LineStore("users.txt").write(["traveler1," + hash_password("Travel123@") + ",Sample Traveler,30,Saudi,Saudi Arabia"])
        LineStore("merchants.txt").write(["Fly Dubai"])
        LineStore("promotions.txt").write(["Test offer, 10% off."])
