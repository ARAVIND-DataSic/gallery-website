import hashlib
import hmac
import json
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import ApiError
from app.models import Order, OrderStatus, Payment, PaymentEvent, PaymentStatus


def initiate_mock_payment(db: Session, order: Order) -> Payment:
    existing = db.scalar(select(Payment).where(Payment.order_id == order.id))
    if existing:
        return existing
    payment = Payment(
        order_id=order.id,
        provider=get_settings().payment_provider,
        provider_reference=f"mock-{order.id}",
        amount_cents=order.total_cents,
        currency=order.currency,
        status=PaymentStatus.PENDING.value,
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment


def process_mock_webhook(db: Session, event_id: str, order_id: str, status: str, payload: dict, signature: str | None = None) -> dict:
    settings = get_settings()
    if settings.payment_provider == "mock" and settings.payment_webhook_secret:
        expected = hmac.new(
            settings.payment_webhook_secret.encode(),
            json.dumps(payload, sort_keys=True).encode(),
            hashlib.sha256,
        ).hexdigest()
        if not hmac.compare_digest(signature or "", expected):
            raise ApiError(400, "Invalid webhook signature")

    existing = db.scalar(select(PaymentEvent).where(PaymentEvent.event_id == event_id))
    if existing:
        return {"duplicate": True, "processed": False}

    order = db.get(Order, order_id)
    if not order:
        raise ApiError(404, "Order was not found")
    payment = db.scalar(select(Payment).where(Payment.order_id == order.id))
    if not payment:
        raise ApiError(404, "Payment was not found")

    payload_hash = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    event_status = status.upper()
    event = PaymentEvent(
        event_id=event_id,
        payment_id=payment.id,
        provider=settings.payment_provider,
        status=event_status,
        payload_hash=payload_hash,
    )
    db.add(event)
    if event_status == "SUCCEEDED":
        payment.status = PaymentStatus.SUCCEEDED.value
        order.status = OrderStatus.PAID.value
    elif event_status == "FAILED":
        payment.status = PaymentStatus.FAILED.value
        order.status = OrderStatus.FAILED.value
    db.commit()
    return {"duplicate": False, "processed": True}
