from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
import re

from app.core.database import get_db
from app.core.dependencies import require_admin
from app.core.exceptions import ApiError
from app.models import Category
from app.schemas.artwork import CategoryCreate, CategoryResponse

router = APIRouter(prefix="/api/categories", tags=["Categories"])


@router.get("", response_model=list[CategoryResponse])
def list_categories(db: Session = Depends(get_db)):
    return db.scalars(select(Category).order_by(Category.name)).all()


@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(category_id: str, db: Session = Depends(get_db)):
    category = db.get(Category, category_id)
    if not category:
        raise ApiError(404, "Category was not found")
    return category


@router.post("", response_model=CategoryResponse, status_code=201)
def create_category(payload: CategoryCreate, db: Session = Depends(get_db), _admin=Depends(require_admin)):
    name = payload.name.strip()
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    if db.scalar(select(Category).where(Category.name.ilike(name))):
        raise ApiError(409, "Category already exists")
    category = Category(name=name, slug=slug)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category
