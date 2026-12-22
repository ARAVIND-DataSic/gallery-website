from fastapi import Depends, Header
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.exceptions import ApiError
from app.models import User


def get_current_user(
    authorization: str = Header(...),
    db: Session = Depends(get_db),
) -> User:
    if not authorization.startswith("Bearer "):
        raise ApiError(401, "Invalid authentication credentials")
    token = authorization.removeprefix("Bearer ").strip()
    try:
        payload = jwt.decode(token, get_settings().jwt_secret_key, algorithms=[get_settings().jwt_algorithm])
        user_id = payload.get("sub")
        if not user_id:
            raise JWTError()
    except JWTError:
        raise ApiError(401, "Invalid or expired access token")
    user = db.get(User, user_id)
    if not user or not user.is_active:
        raise ApiError(401, "Inactive or unknown user")
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "ADMIN":
        raise ApiError(403, "Administrator access required")
    return user


def require_artist(user: User = Depends(get_current_user)) -> User:
    if user.role not in {"ARTIST", "ADMIN"}:
        raise ApiError(403, "Artist access required")
    return user
