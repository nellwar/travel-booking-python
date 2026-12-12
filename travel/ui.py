"""Small helpers for reading input and drawing menus in the terminal."""

from typing import Callable, TypeVar

from . import accounts

T = TypeVar("T")


def show(text: str = "") -> None:
    print(text)


def ask(prompt: str) -> str:
    try:
        return input(prompt).strip()
    except EOFError:
        quit_program()


def quit_program() -> None:
    show("\nGoodbye.")
    raise SystemExit(0)


def banner(title: str) -> None:
    show(f"\n{'-' * 14}<<<<< {title} >>>>>{'-' * 14}")


def menu(title: str, options: list[str], prompt: str = "Choose: ") -> str:
    banner(title)
    for option in options:
        show(option)
    return ask(prompt)


def invalid(count: int) -> None:
    show(f"Sorry, invalid choice. Please enter a number from 1 to {count}.")


def ask_valid(prompt: str, parse: Callable[[str], T], cancel: str = "0") -> T | None:
    """Ask until `parse` accepts the answer. Returns None if the user types the cancel word."""
    while True:
        raw = ask(prompt)
        if raw == cancel:
            return None
        try:
            return parse(raw)
        except ValueError as error:
            show(f"Sorry, {error}")


def login_staff(filename: str, who: str) -> bool:
    """Staff members get three attempts."""
    banner(f"{who} login")
    for _ in range(accounts.MAX_ATTEMPTS):
        username = ask("User name: ")
        password = ask("Password: ")
        if not accounts.meets_length_rules(username, password):
            show(f"Sorry, user name needs {accounts.USERNAME_MIN}+ characters and password {accounts.PASSWORD_MIN}+.")
        elif accounts.staff_login(filename, username, password):
            show("Logged in successfully.")
            return True
        else:
            show("Failed: wrong user name or password.")
    show("Login failed.")
    return False
