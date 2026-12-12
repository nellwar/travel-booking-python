"""System administrator: manage travellers, merchants and promotions."""

from . import accounts, admin_data, ui


def run() -> None:
    if not ui.login_staff(accounts.ADMINS_FILE, "System administrator"):
        return
    while True:
        choice = ui.menu("Administrator", ["1) User management", "2) Update promotions", "3) Logout", "4) Exit"])
        if choice == "1":
            user_management()
        elif choice == "2":
            update_promotions()
        elif choice == "3":
            ui.show("Logged out successfully.")
            return
        elif choice == "4":
            ui.quit_program()
        else:
            ui.invalid(4)


def user_management() -> None:
    while True:
        choice = ui.menu("User management", ["1) Block a traveller", "2) Merchant management", "3) Back"])
        if choice == "1":
            username = ui.ask("Traveller user name to block (0 to cancel): ")
            if username != "0":
                try:
                    accounts.block_traveller(username)
                    ui.show(f"{username} has been blocked.")
                except ValueError as error:
                    ui.show(f"Sorry, {error}")
        elif choice == "2":
            merchant_management()
        elif choice == "3":
            return
        else:
            ui.invalid(3)


def merchant_management() -> None:
    while True:
        ui.show("\nMerchants: " + ", ".join(admin_data.merchants()))
        choice = ui.menu("Merchants", ["1) Add a merchant", "2) Delete a merchant", "3) Back"])
        if choice == "3":
            return
        if choice not in ("1", "2"):
            ui.invalid(3)
            continue
        name = ui.ask("Merchant name: ")
        try:
            if choice == "1":
                ui.show(f"{admin_data.add_merchant(name)} has been added!")
            else:
                ui.show(f"{admin_data.remove_merchant(name)} has been deleted!")
        except ValueError as error:
            ui.show(f"Sorry, {error}")


def update_promotions() -> None:
    ui.show("\nCurrent promotions:")
    for item in admin_data.promotions():
        ui.show(f"  - {item}")
    text = ui.ask("New promotion (0 to cancel): ")
    if text != "0":
        try:
            admin_data.add_promotion(text)
            ui.show("Promotion added.")
        except ValueError as error:
            ui.show(f"Sorry, {error}")
