from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ApiError
from app.models import Artwork, Order, OrderItem, OrderStatus, Quote


def create_order(db: Session, user_id: str, quote_id: str) -> Order:
    quote = db.get(Quote, quote_id)
    if not quote:
        raise ApiError(404, "Quote was not found")
    if quote.user_id not in (None, user_id):
        raise ApiError(403, "Quote belongs to another user")
    expires_at = quote.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at <= datetime.now(timezone.utc):
        raise ApiError(410, "Quote has expired")

    existing = db.scalar(select(Order).where(Order.quote_id == quote_id))
    if existing:
        raise ApiError(409, "An order already exists for this quote")

    try:
        for quote_item in quote.items:
            artwork = db.get(Artwork, quote_item.artwork_id)
            if not artwork or artwork.status != "PUBLISHED":
                raise ApiError(409, "An artwork in the quote is no longer available")
            if artwork.price_cents != quote_item.unit_price_cents:
                raise ApiError(409, "Artwork price changed since the quote was created")
            if artwork.stock < quote_item.quantity:
                raise ApiError(409, "Artwork inventory changed since the quote was created")

        for quote_item in quote.items:
            artwork = db.get(Artwork, quote_item.artwork_id)
            artwork.stock -= quote_item.quantity

        order = Order(
            user_id=user_id,
            quote_id=quote.id,
            currency=quote.currency,
            subtotal_cents=quote.subtotal_cents,
            shipping_cents=quote.shipping_cents,
            tax_cents=quote.tax_cents,
            total_cents=quote.total_cents,
            status=OrderStatus.PAYMENT_PENDING.value,
            inventory_reserved=True,
        )
        db.add(order)
        db.flush()
        for quote_item in quote.items:
            db.add(OrderItem(
                order_id=order.id,
                artwork_id=quote_item.artwork_id,
                title=quote_item.title,
                quantity=quote_item.quantity,
                unit_price_cents=quote_item.unit_price_cents,
            ))
        db.commit()
        db.refresh(order)
        return order
    except ApiError:
        db.rollback()
        raise
    except IntegrityError:
        db.rollback()
        raise ApiError(409, "An order already exists for this quote")
