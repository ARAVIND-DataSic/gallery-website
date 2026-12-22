from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.exceptions import ApiError
from app.models import Artwork, Order, OrderStatus, User
from app.schemas.market import OrderCreateRequest, OrderResponse
from app.services.order_service import create_order

router = APIRouter(prefix="/api/orders", tags=["Orders"])


def order_response(order: Order) -> dict:
    return {
        "id": order.id,
        "status": order.status,
        "currency": order.currency,
        "subtotalCents": order.subtotal_cents,
        "shippingCents": order.shipping_cents,
        "taxCents": order.tax_cents,
        "totalCents": order.total_cents,
        "items": [{
            "artworkId": item.artwork_id,
            "title": item.title,
            "quantity": item.quantity,
            "unitPriceCents": item.unit_price_cents,
            "lineTotalCents": item.quantity * item.unit_price_cents,
        } for item in order.items],
        "createdAt": order.created_at,
    }


@router.post("", response_model=OrderResponse, status_code=201)
def place_order(payload: OrderCreateRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return order_response(create_order(db, user.id, payload.quoteId))


@router.get("", response_model=list[OrderResponse])
def list_orders(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    stmt = select(Order).where(Order.user_id == user.id).order_by(Order.created_at.desc())
    if user.role == "ADMIN":
        stmt = select(Order).order_by(Order.created_at.desc())
    return [order_response(order) for order in db.scalars(stmt).all()]


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    order = db.get(Order, order_id)
    if not order:
        raise ApiError(404, "Order was not found")
    if user.role != "ADMIN" and order.user_id != user.id:
        raise ApiError(403, "You cannot access another customer's order")
    return order_response(order)


@router.post("/{order_id}/cancel", response_model=OrderResponse)
def cancel_order(order_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    order = db.get(Order, order_id)
    if not order:
        raise ApiError(404, "Order was not found")
    if user.role != "ADMIN" and order.user_id != user.id:
        raise ApiError(403, "You cannot cancel another customer's order")
    if order.status in {OrderStatus.SHIPPED.value, OrderStatus.DELIVERED.value, OrderStatus.CANCELLED.value}:
        raise ApiError(409, "Order cannot be cancelled")
    if order.inventory_reserved:
        for item in order.items:
            artwork = db.get(Artwork, item.artwork_id)
            if artwork:
                artwork.stock += item.quantity
        order.inventory_reserved = False
    order.status = OrderStatus.CANCELLED.value
    db.commit()
    db.refresh(order)
    return order_response(order)
