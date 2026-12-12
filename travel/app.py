"""Entry point: the main menu that sends each kind of user to their own page."""

from . import admin, guest, provider, traveller, ui

MENU = ["1) System administrator", "2) Service providers", "3) Guest", "4) Traveller", "5) Exit"]


def main() -> None:
    ui.show("Welcome to First Trip, your travel booking platform.")
    while True:
        choice = ui.menu("Welcome to Our Program", MENU)
        if choice == "1":
            admin.run()
        elif choice == "2":
            provider.run()
        elif choice == "3":
            guest.run()
        elif choice == "4":
            traveller.run()
        elif choice == "5":
            ui.quit_program()
        else:
            ui.invalid(5)
