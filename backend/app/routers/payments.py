from fastapi import APIRouter, Depends, Header
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.exceptions import ApiError
from app.models import Order, User
from app.schemas.market import PaymentInitiateRequest, PaymentResponse, WebhookRequest
from app.services.payment_service import initiate_mock_payment, process_mock_webhook

router = APIRouter(prefix="/api/payments", tags=["Payments"])


@router.post("/initiate", response_model=PaymentResponse)
def initiate(payload: PaymentInitiateRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    order = db.get(Order, payload.orderId)
    if not order:
        raise ApiError(404, "Order was not found")
    if order.user_id != user.id:
        raise ApiError(403, "You cannot initiate payment for another customer's order")
    payment = initiate_mock_payment(db, order)
    return {
        "id": payment.id,
        "orderId": payment.order_id,
        "provider": payment.provider,
        "providerReference": payment.provider_reference,
        "amountCents": payment.amount_cents,
        "currency": payment.currency,
        "status": payment.status,
    }


@router.post("/webhooks/mock", status_code=202)
def mock_webhook(
    payload: WebhookRequest,
    db: Session = Depends(get_db),
    x_webhook_signature: str | None = Header(default=None),
):
    if payload.status not in {"SUCCEEDED", "FAILED"}:
        raise ApiError(400, "Invalid payment status")
    body = payload.model_dump(by_alias=False)
    return process_mock_webhook(
        db,
        payload.eventId,
        payload.orderId,
        payload.status,
        body,
        x_webhook_signature,
    )
