from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.exceptions import ApiError
from app.models import Artist, Artwork, Category, User
from app.schemas.artwork import ArtworkCreate, ArtworkListResponse, ArtworkUpdate

router = APIRouter(prefix="/api/artworks", tags=["Artworks"])


def public_artwork(artwork: Artwork) -> dict:
    return {
        "id": artwork.id,
        "title": artwork.title,
        "artist": artwork.artist.display_name,
        "category": artwork.category.name,
        "priceCents": artwork.price_cents,
        "currency": artwork.currency,
        "stock": artwork.stock,
        "format": artwork.dimensions,
        "imageUrl": artwork.image_url,
        "alt": artwork.alt_text,
        "artworkType": artwork.artwork_type,
        "status": artwork.status,
    }


@router.get("", response_model=list[ArtworkListResponse])
def list_artworks(
    db: Session = Depends(get_db),
    search: str | None = None,
    category: str | None = None,
    artist_id: str | None = None,
    min_price: int | None = Query(default=None, ge=0),
    max_price: int | None = Query(default=None, ge=0),
    sort: str = "featured",
    featured: bool | None = None,
):
    stmt = select(Artwork).where(Artwork.status == "PUBLISHED")
    if search:
        term = f"%{search}%"
        stmt = stmt.join(Artist).where(Artist.display_name.ilike(term) | Artwork.title.ilike(term))
    else:
        stmt = stmt.join(Artist)
    stmt = stmt.join(Category)
    if category:
        stmt = stmt.where(Category.name.ilike(category) | Category.slug.ilike(category))
    if artist_id:
        stmt = stmt.where(Artwork.artist_id == artist_id)
    if featured is not None:
        stmt = stmt.where(Artwork.featured == featured)
    if min_price is not None:
        stmt = stmt.where(Artwork.price_cents >= min_price)
    if max_price is not None:
        stmt = stmt.where(Artwork.price_cents <= max_price)
    if sort == "price_asc":
        stmt = stmt.order_by(Artwork.price_cents.asc())
    elif sort == "price_desc":
        stmt = stmt.order_by(Artwork.price_cents.desc())
    else:
        stmt = stmt.order_by(Artwork.featured.desc(), Artwork.created_at.desc())
    return [public_artwork(item) for item in db.scalars(stmt).all()]


@router.get("/{artwork_id}", response_model=ArtworkListResponse)
def get_artwork(artwork_id: str, db: Session = Depends(get_db)):
    artwork = db.get(Artwork, artwork_id)
    if not artwork or artwork.status != "PUBLISHED":
        raise ApiError(404, "Artwork was not found")
    return public_artwork(artwork)


@router.post("", response_model=ArtworkListResponse, status_code=201)
def create_artwork(payload: ArtworkCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    artist = db.scalar(select(Artist).where(Artist.user_id == user.id))
    if user.role != "ADMIN" and (not artist or artist.status != "APPROVED"):
        raise ApiError(403, "Approved artist profile is required")
    if db.get(Artwork, payload.id):
        raise ApiError(409, "Artwork ID already exists")
    category = db.get(Category, payload.category_id)
    if not category:
        raise ApiError(404, "Category was not found")
    if payload.artwork_type not in {"REPEATABLE_PRINT", "ORIGINAL"}:
        raise ApiError(400, "Invalid artwork type")
    if payload.artwork_type == "ORIGINAL" and payload.stock > 1:
        raise ApiError(400, "Original artwork stock cannot exceed one")
    if payload.currency != "USD":
        raise ApiError(400, "Currency must be USD")
    artwork = Artwork(
        id=payload.id,
        title=payload.title,
        description=payload.description,
        artist_id=(artist.id if artist else payload.id),
        category_id=category.id,
        price_cents=payload.price_cents,
        currency=payload.currency,
        stock=payload.stock,
        artwork_type=payload.artwork_type,
        image_url=str(payload.image_url),
        alt_text=payload.alt_text,
        dimensions=payload.dimensions,
        material=payload.material,
        featured=payload.featured,
    )
    if user.role == "ADMIN":
        admin_artist = db.scalar(select(Artist).limit(1))
        if not admin_artist:
            raise ApiError(400, "Create an artist profile before adding artwork")
        artwork.artist_id = admin_artist.id
    db.add(artwork)
    db.commit()
    db.refresh(artwork)
    return public_artwork(artwork)


@router.patch("/{artwork_id}", response_model=ArtworkListResponse)
def update_artwork(artwork_id: str, payload: ArtworkUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    artwork = db.get(Artwork, artwork_id)
    if not artwork:
        raise ApiError(404, "Artwork was not found")
    artist = db.scalar(select(Artist).where(Artist.user_id == user.id))
    if user.role != "ADMIN" and (not artist or artwork.artist_id != artist.id):
        raise ApiError(403, "You do not own this artwork")
    updates = payload.model_dump(exclude_unset=True)
    artwork_type = updates.get("artwork_type", artwork.artwork_type)
    stock = updates.get("stock", artwork.stock)
    if artwork_type == "ORIGINAL" and stock > 1:
        raise ApiError(400, "Original artwork stock cannot exceed one")
    if "status" in updates and updates["status"] not in {"DRAFT", "PUBLISHED", "ARCHIVED"}:
        raise ApiError(400, "Invalid artwork status")
    for field, value in updates.items():
        setattr(artwork, field, str(value) if field == "image_url" and value is not None else value)
    db.commit()
    db.refresh(artwork)
    return public_artwork(artwork)


@router.delete("/{artwork_id}", status_code=204)
def archive_artwork(artwork_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    artwork = db.get(Artwork, artwork_id)
    if not artwork:
        raise ApiError(404, "Artwork was not found")
    artist = db.scalar(select(Artist).where(Artist.user_id == user.id))
    if user.role != "ADMIN" and (not artist or artwork.artist_id != artist.id):
        raise ApiError(403, "You do not own this artwork")
    artwork.status = "ARCHIVED"
    db.commit()
