from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.exceptions import ApiError
from app.models import User
from app.schemas.auth import UserResponse

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: str, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    if current.role != "ADMIN" and current.id != user_id:
        raise ApiError(403, "You cannot access another user's profile")
    user = db.get(User, user_id)
    if not user:
        raise ApiError(404, "User was not found")
    return user
