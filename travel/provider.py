"""Service provider: manage hotels, car hire, restaurants and flights, and look after bookings."""

from . import accounts, bookings, catalog, ui
from .catalog import ServiceType

SERVICE_MENU = ["1) Hotels", "2) Car Hire", "3) Restaurants", "4) Flights", "5) Booking system", "6) Logout", "7) Exit"]
SERVICE_KEYS = ["hotels", "cars", "restaurants", "flights"]


def run() -> None:
    if not ui.login_staff(accounts.PROVIDERS_FILE, "Service provider"):
        return
    while True:
        choice = ui.menu("Service providers", SERVICE_MENU)
        if choice in ("1", "2", "3", "4"):
            manage(catalog.SERVICES[SERVICE_KEYS[int(choice) - 1]])
        elif choice == "5":
            booking_system()
        elif choice == "6":
            ui.show("Logged out successfully.")
            return
        elif choice == "7":
            ui.quit_program()
        else:
            ui.invalid(7)


def manage(service: ServiceType) -> None:
    while True:
        choice = ui.menu(service.title, ["1) Add", "2) Delete", "3) Update", "4) View", "5) Go back"])
        if choice == "1":
            add(service)
        elif choice == "2":
            delete(service)
        elif choice == "3":
            update(service)
        elif choice == "4":
            ui.show("\n" + catalog.describe(service))
        elif choice == "5":
            return
        else:
            ui.invalid(5)


def add(service: ServiceType) -> None:
    while True:
        name = ui.ask_valid(f"{service.title}: name (0 to go back): ", catalog.clean_text)
        if name is None:
            return
        available = ui.ask_valid(f"{service.available_label}: ", catalog.clean_number)
        price = ui.ask_valid("Price: ", catalog.clean_number)
        if available is None or price is None:
            return
        catalog.add_offer(service, name, available, price)
        ui.show("Added successfully.")
        if ui.ask("Add more? (y/n): ").lower() != "y":
            return


def pick_number(service: ServiceType, action: str) -> int | None:
    ui.show("\n" + catalog.describe(service))
    total = len(catalog.list_offers(service))
    if total == 0:
        return None

    def parse(text: str) -> int:
        if not text.isdigit() or not 1 <= int(text) <= total:
            raise ValueError(f"line {text} does not exist.")
        return int(text)

    return ui.ask_valid(f"Number to {action} (0 to go back): ", parse)


def delete(service: ServiceType) -> None:
    number = pick_number(service, "delete")
    if number is not None:
        removed = catalog.delete_offer(service, number)
        ui.show(f"Line {number} ({removed.name}) has been deleted.")


def update(service: ServiceType) -> None:
    number = pick_number(service, "update")
    if number is None:
        return
    ui.show("0) Name\n1) " + service.available_label + "\n2) Price")
    choice = ui.ask("What do you want to change? ")
    if choice not in ("0", "1", "2"):
        ui.show("Sorry, invalid choice.")
        return
    field = catalog.FIELDS[int(choice)]
    value = ui.ask("New value: ")
    try:
        catalog.update_offer(service, number, field, value)
        ui.show("Updated successfully.")
    except ValueError as error:
        ui.show(f"Sorry, {error}")


def booking_system() -> None:
    """Providers can see every booking without a number, but they cannot make bookings."""
    while True:
        choice = ui.menu("Booking system", ["1) View all bookings", "2) Cancel a booking", "3) Go back"])
        if choice == "1":
            items = bookings.all_bookings()
            ui.show("\nNo bookings yet." if not items else "")
            for booking in items:
                ui.show(booking.to_line())
        elif choice == "2":
            number = ui.ask("Booking number (0 to go back): ")
            if number != "0":
                try:
                    ui.show(f"Booking {bookings.cancel_booking(number).number} cancelled.")
                except ValueError as error:
                    ui.show(f"Sorry, {error}")
        elif choice == "3":
            return
        else:
            ui.invalid(3)
