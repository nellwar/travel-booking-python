"""Accounts: password hashing, staff logins, traveller sign-up, profile and blocking."""

import hashlib
import hmac
import secrets
from dataclasses import dataclass, replace

from .catalog import clean_text
from .storage import LineStore

USERNAME_MIN = 5
PASSWORD_MIN = 8
MAX_ATTEMPTS = 3
ADMINS_FILE = "admins.txt"
PROVIDERS_FILE = "providers.txt"
USERS_FILE = "users.txt"
BLOCKED_FILE = "blocked.txt"


def hash_password(password: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(8)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 120_000)
    return f"{salt}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    salt = stored.split("$", 1)[0]
    return hmac.compare_digest(hash_password(password, salt), stored)


def meets_length_rules(username: str, password: str) -> bool:
    return len(username) >= USERNAME_MIN and len(password) >= PASSWORD_MIN


def staff_login(filename: str, username: str, password: str) -> bool:
    """Check a username and password against an admins/providers file."""
    if not meets_length_rules(username, password):
        return False
    for line in LineStore(filename).read():
        name, stored = line.split(",", 1)
        if name == username:
            return verify_password(password, stored)
    return False


@dataclass(frozen=True)
class User:
    username: str
    password_hash: str
    name: str
    age: int
    nationality: str
    country: str

    def to_line(self) -> str:
        return ",".join([self.username, self.password_hash, self.name, str(self.age), self.nationality, self.country])

    @staticmethod
    def from_line(line: str) -> "User":
        username, stored, name, age, nationality, country = line.split(",")
        return User(username, stored, name, int(age), nationality, country)


def all_users() -> list[User]:
    return [User.from_line(line) for line in LineStore(USERS_FILE).read()]


def find_user(username: str) -> User | None:
    return next((user for user in all_users() if user.username == username), None)


def sign_up(username: str, password: str, password_again: str, name: str, age: str, nationality: str, country: str) -> User:
    username = clean_text(username)
    if password != password_again:
        raise ValueError("Passwords do not match.")
    if len(password) < PASSWORD_MIN:
        raise ValueError(f"Password must be at least {PASSWORD_MIN} characters.")
    if find_user(username):
        raise ValueError("User name already exists.")
    if not age.isdigit() or not 1 <= int(age) <= 120:
        raise ValueError("Age must be a number between 1 and 120.")
    user = User(username, hash_password(password), clean_text(name), int(age), clean_text(nationality), clean_text(country))
    LineStore(USERS_FILE).append(user.to_line())
    return user


def is_blocked(username: str) -> bool:
    return username in LineStore(BLOCKED_FILE).read()


def block_traveller(username: str) -> None:
    username = clean_text(username)
    if find_user(username) is None:
        raise ValueError("No traveller with this user name.")
    if not is_blocked(username):
        LineStore(BLOCKED_FILE).append(username)


def traveller_login(username: str, password: str) -> User:
    user = find_user(username)
    if user is None or not verify_password(password, user.password_hash):
        raise ValueError("Invalid user name or password.")
    if is_blocked(username):
        raise ValueError("This account has been blocked by the administrator.")
    return user


PROFILE_FIELDS = ("username", "password", "name", "age", "nationality", "country")


def update_profile(current: User, field: str, value: str) -> User:
    if field == "username":
        value = clean_text(value)
        if value != current.username and find_user(value):
            raise ValueError("User name already exists.")
        updated = replace(current, username=value)
    elif field == "password":
        if len(value) < PASSWORD_MIN:
            raise ValueError(f"Password must be at least {PASSWORD_MIN} characters.")
        updated = replace(current, password_hash=hash_password(value))
    elif field == "age":
        if not value.isdigit() or not 1 <= int(value) <= 120:
            raise ValueError("Age must be a number between 1 and 120.")
        updated = replace(current, age=int(value))
    elif field in ("name", "nationality", "country"):
        updated = replace(current, **{field: clean_text(value)})
    else:
        raise ValueError(f"Unknown field: {field}")
    store = LineStore(USERS_FILE)
    lines = store.read()
    for position, line in enumerate(lines):
        if User.from_line(line).username == current.username:
            lines[position] = updated.to_line()
    store.write(lines)
    return updated
