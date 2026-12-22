from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.core.exceptions import ApiError
from app.core.security import create_access_token, hash_password, validate_password, verify_password
from app.models import User
from app.schemas.auth import (
    ChangePasswordRequest,
    LoginRequest,
    ProfileUpdateRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    if payload.role not in {"CUSTOMER", "ARTIST"}:
        raise ApiError(400, "Role must be CUSTOMER or ARTIST")
    if db.scalar(select(User).where(User.email == str(payload.email).lower())):
        raise ApiError(409, "An account with this email already exists")
    try:
        validate_password(payload.password)
    except ValueError as exc:
        raise ApiError(400, str(exc))
    user = User(
        email=str(payload.email).lower(),
        password_hash=hash_password(payload.password),
        full_name=payload.full_name.strip(),
        role=payload.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == str(payload.email).lower()))
    if not user or not verify_password(payload.password, user.password_hash):
        raise ApiError(401, "Incorrect email or password")
    if not user.is_active:
        raise ApiError(403, "Account is inactive")
    return TokenResponse(access_token=create_access_token(user.id))


@router.post("/logout", status_code=204)
def logout():
    return None


@router.get("/me", response_model=UserResponse)
def me(user: User = Depends(get_current_user)):
    return user


@router.patch("/me", response_model=UserResponse)
def update_me(payload: ProfileUpdateRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if payload.full_name is not None:
        user.full_name = payload.full_name.strip()
    db.commit()
    db.refresh(user)
    return user


@router.post("/change-password", status_code=204)
def change_password(payload: ChangePasswordRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if not verify_password(payload.current_password, user.password_hash):
        raise ApiError(400, "Current password is incorrect")
    try:
        validate_password(payload.new_password)
    except ValueError as exc:
        raise ApiError(400, str(exc))
    user.password_hash = hash_password(payload.new_password)
    db.commit()
