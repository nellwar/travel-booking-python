"""Create the demo data files in ./data (existing files are overwritten).

Run from the project root:  python scripts/seed_data.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from travel import storage  # noqa: E402
from travel.accounts import hash_password  # noqa: E402
from travel.storage import LineStore  # noqa: E402

DATA = {
    "hotels.txt": [
        "Hilton Riyadh, Rooms available: 12, Price: 150",
        "Marriott Jeddah, Rooms available: 8, Price: 130",
        "Rotana Dubai, Rooms available: 20, Price: 110",
    ],
    "cars.txt": [
        "Toyota Camry, Cars available: 6, Price: 45",
        "Hyundai Elantra, Cars available: 10, Price: 35",
    ],
    "restaurants.txt": [
        "Al Baik Table, Tables available: 15, Price: 20",
        "Najd Village, Tables available: 9, Price: 40",
    ],
    "flights.txt": [
        "Saudi Airways RUH-DXB, Seats available: 40, Price: 220",
        "Qatar Airways JED-DOH, Seats available: 25, Price: 260",
        "Fly Dubai DXB-RUH, Seats available: 30, Price: 180",
    ],
    "merchants.txt": ["Saudi Airways", "Qatar Airways", "Fly Dubai"],
    "promotions.txt": ["Book a trip to Riyadh this month and get 10% off your first hotel night."],
    "bookings.txt": [],
    "blocked.txt": [],
    "admins.txt": ["admin1," + hash_password("Admin123@")],
    "providers.txt": ["user1," + hash_password("Admin123@")],
    "users.txt": ["traveler1," + hash_password("Travel123@") + ",Sample Traveler,30,Saudi,Saudi Arabia"],
}

for filename, lines in DATA.items():
    LineStore(filename).write(lines)
print(f"Demo data written to {storage.data_dir()}")
