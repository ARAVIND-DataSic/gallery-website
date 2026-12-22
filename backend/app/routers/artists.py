from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user, require_admin
from app.core.exceptions import ApiError
from app.models import Artist, Artwork, User
from app.schemas.artwork import ArtistCreate, ArtistResponse, ArtistUpdate, ArtworkListResponse

router = APIRouter(prefix="/api/artists", tags=["Artists"])


@router.post("/me", response_model=ArtistResponse, status_code=201)
def create_artist(payload: ArtistCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.role not in {"ARTIST", "ADMIN"}:
        raise ApiError(403, "Artist role is required")
    if db.scalar(select(Artist).where(Artist.user_id == user.id)):
        raise ApiError(409, "Artist profile already exists")
    artist = Artist(
        user_id=user.id,
        display_name=payload.display_name,
        biography=payload.biography,
        profile_image_url=str(payload.profile_image_url) if payload.profile_image_url else None,
        website_url=str(payload.website_url) if payload.website_url else None,
        instagram_url=str(payload.instagram_url) if payload.instagram_url else None,
    )
    db.add(artist)
    db.commit()
    db.refresh(artist)
    return artist


@router.get("", response_model=list[ArtistResponse])
def list_artists(db: Session = Depends(get_db)):
    return db.scalars(select(Artist).order_by(Artist.display_name)).all()


@router.get("/{artist_id}", response_model=ArtistResponse)
def get_artist(artist_id: str, db: Session = Depends(get_db)):
    artist = db.get(Artist, artist_id)
    if not artist:
        raise ApiError(404, "Artist was not found")
    return artist


@router.patch("/me", response_model=ArtistResponse)
def update_artist(payload: ArtistUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    artist = db.scalar(select(Artist).where(Artist.user_id == user.id))
    if not artist:
        raise ApiError(404, "Artist profile was not found")
    for field in ("display_name", "biography"):
        value = getattr(payload, field)
        if value is not None:
            setattr(artist, field, value)
    for field in ("profile_image_url", "website_url", "instagram_url"):
        value = getattr(payload, field)
        if value is not None:
            setattr(artist, field, str(value))
    db.commit()
    db.refresh(artist)
    return artist


@router.post("/{artist_id}/approve", response_model=ArtistResponse)
def approve_artist(artist_id: str, db: Session = Depends(get_db), _admin=Depends(require_admin)):
    artist = db.get(Artist, artist_id)
    if not artist:
        raise ApiError(404, "Artist was not found")
    artist.status = "APPROVED"
    db.commit()
    db.refresh(artist)
    return artist
