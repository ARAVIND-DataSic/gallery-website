from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_admin
from app.core.exceptions import ApiError
from app.models import Artist, Artwork, Order, Payment, User
from app.schemas.auth import UserResponse

router = APIRouter(prefix="/api/admin", tags=["Admin"], dependencies=[Depends(require_admin)])


@router.get("/users", response_model=list[UserResponse])
def list_users(db: Session = Depends(get_db)):
    return db.scalars(select(User).order_by(User.created_at.desc())).all()


@router.get("/artists")
def list_artists(db: Session = Depends(get_db)):
    return [{
        "id": a.id,
        "displayName": a.display_name,
        "status": a.status,
        "userId": a.user_id,
    } for a in db.scalars(select(Artist).order_by(Artist.display_name)).all()]


@router.post("/artists/{artist_id}/suspend")
def suspend_artist(artist_id: str, db: Session = Depends(get_db)):
    artist = db.get(Artist, artist_id)
    if not artist:
        raise ApiError(404, "Artist was not found")
    artist.status = "SUSPENDED"
    db.commit()
    return {"id": artist.id, "status": artist.status}


@router.post("/artworks/{artwork_id}/archive")
def moderate_artwork(artwork_id: str, db: Session = Depends(get_db)):
    artwork = db.get(Artwork, artwork_id)
    if not artwork:
        raise ApiError(404, "Artwork was not found")
    artwork.status = "ARCHIVED"
    db.commit()
    return {"id": artwork.id, "status": artwork.status}


@router.get("/orders")
def list_orders(db: Session = Depends(get_db)):
    return [{"id": o.id, "status": o.status, "totalCents": o.total_cents} for o in db.scalars(select(Order)).all()]


@router.get("/payments")
def list_payments(db: Session = Depends(get_db)):
    return [{
        "id": p.id,
        "orderId": p.order_id,
        "status": p.status,
        "amountCents": p.amount_cents,
    } for p in db.scalars(select(Payment)).all()]


@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db)):
    return {
        "users": db.scalar(select(func.count()).select_from(User)) or 0,
        "artists": db.scalar(select(func.count()).select_from(Artist)) or 0,
        "artworks": db.scalar(select(func.count()).select_from(Artwork)) or 0,
        "orders": db.scalar(select(func.count()).select_from(Order)) or 0,
    }
