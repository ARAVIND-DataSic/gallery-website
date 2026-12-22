from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.exceptions import ApiError
from app.models import Artwork, ArtworkType, Cart, CartItem, User
from app.schemas.market import CartItemRequest, CartItemUpdate, CartResponse

router = APIRouter(prefix="/api/cart", tags=["Cart"])


def get_cart(db: Session, user_id: str) -> Cart:
    cart = db.scalar(select(Cart).where(Cart.user_id == user_id))
    if not cart:
        cart = Cart(user_id=user_id)
        db.add(cart)
        db.commit()
        db.refresh(cart)
    return cart


@router.get("", response_model=CartResponse)
def get_cart_contents(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    cart = get_cart(db, user.id)
    items = []
    subtotal = 0
    for item in cart.items:
        line = item.quantity * item.artwork.price_cents
        subtotal += line
        items.append({
            "artworkId": item.artwork_id,
            "title": item.artwork.title,
            "quantity": item.quantity,
            "priceCents": item.artwork.price_cents,
            "lineTotalCents": line,
            "stock": item.artwork.stock,
        })
    return {"items": items, "subtotalCents": subtotal}


@router.post("/items", response_model=CartResponse, status_code=201)
def add_cart_item(payload: CartItemRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    artwork = db.get(Artwork, payload.artwork_id)
    if not artwork or artwork.status != "PUBLISHED":
        raise ApiError(404, "Artwork was not found")
    if payload.quantity > artwork.stock:
        raise ApiError(409, "Insufficient stock")
    if artwork.artwork_type == ArtworkType.ORIGINAL.value and payload.quantity != 1:
        raise ApiError(400, "Original artwork quantity must be one")
    cart = get_cart(db, user.id)
    item = db.scalar(select(CartItem).where(CartItem.cart_id == cart.id, CartItem.artwork_id == artwork.id))
    quantity = payload.quantity if not item else item.quantity + payload.quantity
    if quantity > artwork.stock:
        raise ApiError(409, "Insufficient stock")
    if artwork.artwork_type == ArtworkType.ORIGINAL.value:
        quantity = 1
    if item:
        item.quantity = quantity
    else:
        db.add(CartItem(cart_id=cart.id, artwork_id=artwork.id, quantity=quantity))
    db.commit()
    return get_cart_contents(db, user)



@router.patch("/items/{artwork_id}", response_model=CartResponse)
def update_cart_item(artwork_id: str, payload: CartItemUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    cart = get_cart(db, user.id)
    item = db.scalar(select(CartItem).where(CartItem.cart_id == cart.id, CartItem.artwork_id == artwork_id))
    if not item:
        raise ApiError(404, "Cart item was not found")
    if payload.quantity > item.artwork.stock:
        raise ApiError(409, "Insufficient stock")
    if item.artwork.artwork_type == ArtworkType.ORIGINAL.value and payload.quantity != 1:
        raise ApiError(400, "Original artwork quantity must be one")
    item.quantity = payload.quantity
    db.commit()
    return get_cart_contents(db, user)


@router.delete("/items/{artwork_id}", status_code=204)
def remove_cart_item(artwork_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    cart = get_cart(db, user.id)
    item = db.scalar(select(CartItem).where(CartItem.cart_id == cart.id, CartItem.artwork_id == artwork_id))
    if not item:
        raise ApiError(404, "Cart item was not found")
    db.delete(item)
    db.commit()


@router.delete("", status_code=204)
def clear_cart(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    cart = get_cart(db, user.id)
    for item in list(cart.items):
        db.delete(item)
    db.commit()
