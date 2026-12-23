from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.core.exceptions import ApiError
from app.core.config import get_settings
from app.models import Artwork, ArtworkType


@dataclass
class QuoteLine:
    artwork_id: str
    title: str
    quantity: int
    unit_price_cents: int

    @property
    def line_total_cents(self) -> int:
        return self.quantity * self.unit_price_cents


def build_quote_lines(db: Session, items: list[tuple[str, int]]) -> tuple[list[QuoteLine], str]:
    settings = get_settings()
    lines: list[QuoteLine] = []
    currency = settings.default_currency
    totals: dict[str, int] = {}
    for artwork_id, quantity in items:
        totals[artwork_id] = totals.get(artwork_id, 0) + quantity
    for artwork_id, quantity in totals.items():
        artwork = db.get(Artwork, artwork_id)
        if not artwork or artwork.status != "PUBLISHED":
            raise ApiError(404, f"Artwork '{artwork_id}' was not found")
        if quantity > artwork.stock:
            raise ApiError(409, f"Insufficient stock for artwork '{artwork_id}'")
        if artwork.artwork_type == ArtworkType.ORIGINAL.value and quantity != 1:
            raise ApiError(409, "Original artworks require a quantity of one")
        if currency != artwork.currency:
            currency = artwork.currency
        lines.append(QuoteLine(artwork.id, artwork.title, quantity, artwork.price_cents))
    return lines, currency


def calculate_totals(lines: list[QuoteLine], currency: str) -> dict:
    settings = get_settings()
    if currency != settings.default_currency:
        raise ApiError(400, "Quote items must use the configured currency")
    subtotal = sum(line.line_total_cents for line in lines)
    shipping = settings.shipping_cents
    tax = (subtotal + shipping) * settings.tax_bps // 10000
    return {
        "subtotal": subtotal,
        "shipping": shipping,
        "tax": tax,
        "total": subtotal + shipping + tax,
    }
