from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.config import get_settings
from app.core.dependencies import get_current_user
from app.models import Quote, QuoteItem, User
from app.schemas.market import QuoteRequest, QuoteResponse
from app.services.pricing_service import build_quote_lines, calculate_totals

router = APIRouter(prefix="/api/quotes", tags=["Quotes"])


@router.post("", response_model=QuoteResponse)
def create_quote(payload: QuoteRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    lines, currency = build_quote_lines(db, [(item.artworkId, item.quantity) for item in payload.items])
    totals = calculate_totals(lines, currency)
    expires = datetime.now(timezone.utc) + timedelta(minutes=get_settings().quote_expire_minutes)
    quote = Quote(
        user_id=user.id,
        currency=currency,
        subtotal_cents=totals["subtotal"],
        shipping_cents=totals["shipping"],
        tax_cents=totals["tax"],
        total_cents=totals["total"],
        expires_at=expires,
    )
    db.add(quote)
    db.flush()
    for line in lines:
        db.add(QuoteItem(
            quote_id=quote.id,
            artwork_id=line.artwork_id,
            title=line.title,
            quantity=line.quantity,
            unit_price_cents=line.unit_price_cents,
        ))
    db.commit()
    db.refresh(quote)
    return {
        "quoteId": quote.id,
        "currency": quote.currency,
        "items": [{
            "artworkId": line.artwork_id,
            "title": line.title,
            "quantity": line.quantity,
            "unitPriceCents": line.unit_price_cents,
            "lineTotalCents": line.line_total_cents,
        } for line in lines],
        "subtotalCents": quote.subtotal_cents,
        "shippingCents": quote.shipping_cents,
        "taxCents": quote.tax_cents,
        "totalCents": quote.total_cents,
        "expiresAt": quote.expires_at,
    }
