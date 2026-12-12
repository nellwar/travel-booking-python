"""Traveller: browse, book, look up and cancel bookings, and manage the profile."""

from . import accounts, admin_data, bookings, catalog, ui
from .accounts import User
from .catalog import ServiceType

MENU = ["1) Hotels", "2) Car Hire", "3) Restaurants", "4) Flights", "5) Profile", "6) Logout"]
SERVICE_KEYS = ["hotels", "cars", "restaurants", "flights"]


def login() -> User | None:
    ui.banner("Traveller login")
    for _ in range(accounts.MAX_ATTEMPTS):
        username = ui.ask("User name (0 to go back): ")
        if username == "0":
            return None
        try:
            return accounts.traveller_login(username, ui.ask("Password: "))
        except ValueError as error:
            ui.show(f"Sorry, {error}")
    ui.show("Login failed.")
    return None


def run() -> None:
    user = login()
    if user is None:
        return
    ui.show(f"\nWelcome, {user.name}!")
    while True:
        promotion = admin_data.latest_promotion()
        if promotion:
            ui.show(f"\n*** OFFER: {promotion} ***")
        choice = ui.menu("Traveller", MENU)
        if choice in ("1", "2", "3", "4"):
            service = catalog.SERVICES[SERVICE_KEYS[int(choice) - 1]]
            ui.show("\n" + catalog.describe(service))
            booking_menu(service, user)
        elif choice == "5":
            user = profile(user)
        elif choice == "6":
            ui.show("Logged out successfully.")
            return
        else:
            ui.invalid(6)


def booking_menu(service: ServiceType, user: User) -> None:
    while True:
        choice = ui.menu(f"{service.title} bookings", ["1) Make a booking", "2) View a booking", "3) Cancel a booking", "4) Go back"])
        if choice == "1":
            make_booking(service, user)
        elif choice == "2":
            view_booking()
        elif choice == "3":
            cancel_booking()
        elif choice == "4":
            return
        else:
            ui.invalid(4)


def make_booking(service: ServiceType, user: User) -> None:
    offers = catalog.list_offers(service)
    if not offers:
        ui.show("Nothing to book yet.")
        return
    ui.show("\n" + catalog.describe(service))
    number = ui.ask_valid("Number to book (0 to go back): ", _positive_int)
    if number is None:
        return
    quantity = ui.ask_valid("Quantity: ", _positive_int)
    day = ui.ask_valid("Date (YYYY-MM-DD): ", bookings.parse_date)
    slot = ui.ask("Time: 1) 12 PM  2) 9 PM  3) 12 AM : ")
    if None in (quantity, day):
        return
    if ui.ask("Confirm the booking? (y/n): ").lower() != "y":
        ui.show("Booking was not made.")
        return
    try:
        booking = bookings.make_booking(service, number, user.name, quantity, day, slot)
    except ValueError as error:
        ui.show(f"Sorry, {error}")
        return
    ui.show("\nBooking successful. Keep your booking number!")
    ui.show(booking.to_line())


def view_booking() -> None:
    number = ui.ask("Booking number (0 to go back): ")
    if number == "0":
        return
    booking = bookings.find_booking(number)
    ui.show(booking.to_line() if booking else "Sorry, booking number not found.")


def cancel_booking() -> None:
    number = ui.ask("Booking number to cancel (0 to go back): ")
    if number == "0":
        return
    try:
        ui.show(f"Booking {bookings.cancel_booking(number).number} cancelled.")
    except ValueError as error:
        ui.show(f"Sorry, {error}")


def profile(user: User) -> User:
    while True:
        ui.banner("Profile")
        for label, value in zip(accounts.PROFILE_FIELDS, (user.username, "********", user.name, user.age, user.nationality, user.country)):
            ui.show(f"  {label}: {value}")
        choice = ui.ask("Change: 1) User name 2) Password 3) Name 4) Age 5) Nationality 6) Country 7) Back : ")
        if choice == "7":
            return user
        if choice not in ("1", "2", "3", "4", "5", "6"):
            ui.show("Sorry, invalid choice.")
            continue
        field = accounts.PROFILE_FIELDS[int(choice) - 1]
        try:
            user = accounts.update_profile(user, field, ui.ask(f"New {field}: "))
            ui.show("Updated successfully.")
        except ValueError as error:
            ui.show(f"Sorry, {error}")


def _positive_int(text: str) -> int:
    if not text.isdigit() or int(text) < 1:
        raise ValueError("please enter a number of 1 or more.")
    return int(text)
