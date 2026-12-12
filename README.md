# First Trip: Travel Booking System (Python)

A command-line travel booking platform with four kinds of users: **administrator**, **service provider**, **guest** and **traveller**. Hotels, car hire, restaurants and flights are managed and booked through terminal menus. All data lives in plain text files, with no database.

> **About this repository.** First Trip started as a university group assignment (Programming with Python, team of four, 2024) in which each member built one role. I built the **Service Provider** module. The original source files were not kept, so in December 2026 I **rebuilt the whole system from the assignment report** as a clean, tested project, using Claude Code as my AI coding assistant. The behaviour follows the report; the structure, validation, password hashing and tests are new.

## Roles and features

| Role | What they can do |
|---|---|
| **System administrator** | Log in (3 attempts), block travellers, add or delete merchants, publish promotions |
| **Service provider** | Log in (3 attempts), add / update / delete / view hotels, car hire, restaurants and flights, see every booking and cancel one |
| **Guest** | Browse all services, see the current offer, sign up, log in as a traveller |
| **Traveller** | Log in, browse, **book** (quantity, date, time slot), **view** or **cancel** a booking by its number, edit the profile |

Details that are worth knowing:
- One reusable set of functions serves all four service types; only the file name and the label change.
- Booking numbers (`B0001`, `B0002`, ...) are required to view or cancel a booking. Stock is reduced when a booking is made and restored when it is cancelled.
- Dates are checked (`YYYY-MM-DD`, not in the past) and time slots are `12 PM`, `9 PM` or `12 AM`.
- Passwords are stored as salted PBKDF2-SHA256 hashes, never as plain text. Staff user names need 5+ characters and passwords 8+.
- A blocked traveller cannot log in.

## Run it

Python 3.10 or newer, no dependencies.

```bash
python main.py
```

Demo accounts (the data in `data/` is sample data):

| Role | User name | Password |
|---|---|---|
| Administrator | `admin1` | `Admin123@` |
| Service provider | `user1` | `Admin123@` |
| Traveller | `traveler1` | `Travel123@` |

Reset the demo data at any time with `python scripts/seed_data.py`.

## Tests

```bash
python -m unittest discover -s tests -v
```

20 tests cover storage, validation, accounts, bookings (including stock handling), and full scripted sessions that drive the real menus for each role.

## Project layout

```
main.py              entry point
travel/
  app.py             main menu
  admin.py provider.py guest.py traveller.py   one page per role
  catalog.py         the four services and their offers
  bookings.py        make, find and cancel bookings
  accounts.py        hashing, logins, sign-up, profile, blocking
  admin_data.py      merchants and promotions
  storage.py         line-based text-file storage
  ui.py              menus and input helpers
data/                sample text files
tests/               unit and end-to-end tests
```

## Tech
`Python` `File handling` `Functions and modules` `Input validation` `unittest`
