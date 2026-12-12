"""Services offered on the platform (hotels, car hire, restaurants, flights).

All four services share one set of functions: only the file name and the
label of the "available" field change.
"""

from dataclasses import dataclass

from .storage import LineStore


@dataclass(frozen=True)
class ServiceType:
    key: str
    title: str
    filename: str
    available_label: str


SERVICES: dict[str, ServiceType] = {
    "hotels": ServiceType("hotels", "Hotels", "hotels.txt", "Rooms available"),
    "cars": ServiceType("cars", "Car Hire", "cars.txt", "Cars available"),
    "restaurants": ServiceType("restaurants", "Restaurants", "restaurants.txt", "Tables available"),
    "flights": ServiceType("flights", "Flights", "flights.txt", "Seats available"),
}

FIELDS = ("Name", "Available", "Price")


@dataclass(frozen=True)
class Offer:
    name: str
    available: int
    price: int


def clean_text(text: str) -> str:
    """Records are comma separated, so commas are not allowed in free text."""
    text = text.strip()
    if not text:
        raise ValueError("This field cannot be empty.")
    if "," in text:
        raise ValueError("Commas are not allowed.")
    return text


def clean_number(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        raise ValueError("Please enter a whole number.") from None
    if value < 0:
        raise ValueError("The number cannot be negative.")
    return value


def format_offer(service: ServiceType, offer: Offer) -> str:
    return f"{offer.name}, {service.available_label}: {offer.available}, Price: {offer.price}"


def parse_offer(line: str) -> Offer:
    name, available, price = line.split(", ")
    return Offer(name, int(available.split(": ")[1]), int(price.split(": ")[1]))


def store(service: ServiceType) -> LineStore:
    return LineStore(service.filename)


def list_offers(service: ServiceType) -> list[Offer]:
    return [parse_offer(line) for line in store(service).read()]


def describe(service: ServiceType) -> str:
    offers = list_offers(service)
    if not offers:
        return f"{service.title} list is empty."
    rows = [f"{service.title} list:"]
    for number, offer in enumerate(offers, start=1):
        rows.append(f"{number}. {format_offer(service, offer)}")
    return "\n".join(rows)


def add_offer(service: ServiceType, name: str, available: int, price: int) -> Offer:
    offer = Offer(clean_text(name), available, price)
    store(service).append(format_offer(service, offer))
    return offer


def delete_offer(service: ServiceType, index: int) -> Offer:
    return parse_offer(store(service).delete(index))


def update_offer(service: ServiceType, index: int, field: str, value: str) -> Offer:
    current = parse_offer(store(service).get(index))
    if field == "Name":
        current = Offer(clean_text(value), current.available, current.price)
    elif field == "Available":
        current = Offer(current.name, clean_number(value), current.price)
    elif field == "Price":
        current = Offer(current.name, current.available, clean_number(value))
    else:
        raise ValueError(f"Unknown field: {field}")
    store(service).replace(index, format_offer(service, current))
    return current


def adjust_stock(service: ServiceType, name: str, delta: int) -> None:
    """Change the available quantity of the offer called `name` (if it still exists)."""
    lines = store(service).read()
    for position, line in enumerate(lines):
        offer = parse_offer(line)
        if offer.name == name:
            updated = Offer(offer.name, max(0, offer.available + delta), offer.price)
            lines[position] = format_offer(service, updated)
            store(service).write(lines)
            return
