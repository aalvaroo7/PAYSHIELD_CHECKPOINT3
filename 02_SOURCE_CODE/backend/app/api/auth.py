from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, get_db
from app.core.security import create_access_token, verify_password
from app.models.entities import User
from app.schemas.auth import AuthenticatedUser, LoginRequest, LoginResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest, db: Annotated[Session, Depends(get_db)]) -> LoginResponse:
    users = db.scalars(select(User).where(User.email == payload.email.lower())).all()
    user = users[0] if len(users) == 1 else None
    if user is None or not verify_password(payload.password, user.password_hash) or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Email o contraseña incorrectos")
    return LoginResponse(access_token=create_access_token(user.id), user=AuthenticatedUser.model_validate(user))


@router.get("/me", response_model=AuthenticatedUser)
def me(current_user: Annotated[User, Depends(get_current_user)]) -> AuthenticatedUser:
    return AuthenticatedUser.model_validate(current_user)

