"""Bookings: make, look up and cancel. A booking number is needed to view or cancel one."""

from dataclasses import dataclass
from datetime import date

from . import catalog
from .catalog import ServiceType, clean_text
from .storage import LineStore

BOOKINGS_FILE = "bookings.txt"
TIME_SLOTS = {"1": "12 PM", "2": "9 PM", "3": "12 AM"}


@dataclass(frozen=True)
class Booking:
    number: str
    customer: str
    service: str
    item: str
    day: str
    time: str
    quantity: int
    unit_price: int

    @property
    def total(self) -> int:
        return self.unit_price * self.quantity

    def to_line(self) -> str:
        return (
            f"Booking Number: {self.number}, Customer: {self.customer}, Service: {self.service}, "
            f"Item: {self.item}, Date: {self.day}, Time: {self.time}, Quantity: {self.quantity}, "
            f"Price for one: ${self.unit_price}, Total Amount: ${self.total}"
        )

    @staticmethod
    def from_line(line: str) -> "Booking":
        fields = dict(part.split(": ", 1) for part in line.split(", "))
        return Booking(
            fields["Booking Number"], fields["Customer"], fields["Service"], fields["Item"], fields["Date"],
            fields["Time"], int(fields["Quantity"]), int(fields["Price for one"].lstrip("$")),
        )


def all_bookings() -> list[Booking]:
    return [Booking.from_line(line) for line in LineStore(BOOKINGS_FILE).read()]


def _next_number() -> str:
    numbers = [int(booking.number[1:]) for booking in all_bookings()]
    return f"B{max(numbers, default=0) + 1:04d}"


def parse_date(text: str) -> str:
    try:
        chosen = date.fromisoformat(text.strip())
    except ValueError:
        raise ValueError("Use the format YYYY-MM-DD.") from None
    if chosen < date.today():
        raise ValueError("The date cannot be in the past.")
    return chosen.isoformat()


def make_booking(service: ServiceType, offer_number: int, customer: str, quantity: int, day: str, slot: str) -> Booking:
    offers = catalog.list_offers(service)
    if not 1 <= offer_number <= len(offers):
        raise ValueError("Invalid number.")
    offer = offers[offer_number - 1]
    if slot not in TIME_SLOTS:
        raise ValueError("Time must be 1, 2 or 3.")
    if quantity < 1:
        raise ValueError("Quantity must be at least 1.")
    if quantity > offer.available:
        raise ValueError(f"Only {offer.available} left.")
    booking = Booking(_next_number(), clean_text(customer), service.title, offer.name, parse_date(day),
                      TIME_SLOTS[slot], quantity, offer.price)
    LineStore(BOOKINGS_FILE).append(booking.to_line())
    catalog.adjust_stock(service, offer.name, -quantity)
    return booking


def find_booking(number: str) -> Booking | None:
    number = number.strip().upper()
    return next((booking for booking in all_bookings() if booking.number == number), None)


def cancel_booking(number: str) -> Booking:
    booking = find_booking(number)
    if booking is None:
        raise ValueError("Booking number not found.")
    store = LineStore(BOOKINGS_FILE)
    store.write([line for line in store.read() if Booking.from_line(line).number != booking.number])
    service = next(s for s in catalog.SERVICES.values() if s.title == booking.service)
    catalog.adjust_stock(service, booking.item, booking.quantity)
    return booking
