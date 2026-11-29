"""Small sample menu used by the local ServeWise demo."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MenuItem:
    name: str
    price_inr: int
    stock: int
    description: str


MENU: tuple[MenuItem, ...] = (
    MenuItem("paneer butter masala", 300, 5, "Paneer in a mild tomato and butter gravy"),
    MenuItem("chicken burger", 220, 3, "Grilled chicken patty with lettuce"),
    MenuItem("vegetable biryani", 190, 8, "Spiced rice with seasonal vegetables"),
    MenuItem("masala dosa", 120, 2, "Crisp dosa with potato masala"),
    MenuItem("white sauce pasta", 240, 0, "Creamy pasta; currently sold out"),
)

MENU_BY_NAME = {item.name: item for item in MENU}


def match_menu_item(query: str) -> MenuItem | None:
    """Resolve common natural-language variants to one sample menu item."""
    import difflib

    value = " ".join(query.lower().strip().split())
    if not value:
        return None
    if value in MENU_BY_NAME:
        return MENU_BY_NAME[value]
    aliases = {
        "paneer": "paneer butter masala",
        "butter paneer": "paneer butter masala",
        "burger": "chicken burger",
        "chicken burger": "chicken burger",
        "biryani": "vegetable biryani",
        "veg biryani": "vegetable biryani",
        "dosa": "masala dosa",
        "pasta": "white sauce pasta",
    }
    if value in aliases:
        return MENU_BY_NAME[aliases[value]]
    for item in MENU:
        if item.name in value or value in item.name:
            return item
    close = difflib.get_close_matches(value, MENU_BY_NAME, n=1, cutoff=0.64)
    return MENU_BY_NAME[close[0]] if close else None
