"""Guest: browse the services, sign up, or log in as a traveller."""

from . import accounts, admin_data, catalog, traveller, ui

MENU = ["1) Hotels", "2) Car Hire", "3) Restaurants", "4) Flights", "5) Sign up", "6) Login", "7) Back"]
SERVICE_KEYS = ["hotels", "cars", "restaurants", "flights"]


def show_promotion() -> None:
    promotion = admin_data.latest_promotion()
    if promotion:
        ui.show(f"\n*** OFFER: {promotion} ***")


def run() -> None:
    while True:
        show_promotion()
        choice = ui.menu("Guest", MENU)
        if choice in ("1", "2", "3", "4"):
            ui.show("\n" + catalog.describe(catalog.SERVICES[SERVICE_KEYS[int(choice) - 1]]))
        elif choice == "5":
            sign_up()
        elif choice == "6":
            traveller.run()
        elif choice == "7":
            return
        else:
            ui.invalid(7)


def sign_up() -> None:
    ui.banner("Sign up")
    ui.show("Type 0 as the user name to go back.")
    while True:
        username = ui.ask("User name: ")
        if username == "0":
            return
        details = [ui.ask("Password (8+ characters): "), ui.ask("Repeat password: "), ui.ask("Name: "),
                   ui.ask("Age: "), ui.ask("Nationality: "), ui.ask("Country: ")]
        try:
            accounts.sign_up(username, *details)
            ui.show("Signed up successfully. You can log in now.")
            return
        except ValueError as error:
            ui.show(f"Sorry, {error}")
