"""Data managed by the administrator: merchants (partner companies) and promotions."""

from .catalog import clean_text
from .storage import LineStore

MERCHANTS_FILE = "merchants.txt"
PROMOTIONS_FILE = "promotions.txt"


def merchants() -> list[str]:
    return LineStore(MERCHANTS_FILE).read()


def add_merchant(name: str) -> str:
    name = clean_text(name)
    if name.lower() in (m.lower() for m in merchants()):
        raise ValueError("This merchant already exists.")
    LineStore(MERCHANTS_FILE).append(name)
    return name


def remove_merchant(name: str) -> str:
    store = LineStore(MERCHANTS_FILE)
    lines = store.read()
    match = next((m for m in lines if m.lower() == name.strip().lower()), None)
    if match is None:
        raise ValueError("Merchant not found.")
    lines.remove(match)
    store.write(lines)
    return match


def promotions() -> list[str]:
    return LineStore(PROMOTIONS_FILE).read()


def add_promotion(text: str) -> str:
    text = text.strip()
    if not text:
        raise ValueError("The promotion cannot be empty.")
    LineStore(PROMOTIONS_FILE).append(text)
    return text


def latest_promotion() -> str | None:
    items = promotions()
    return items[-1] if items else None

