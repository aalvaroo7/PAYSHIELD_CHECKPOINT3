from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import SESSION_COOKIE, get_current_user, get_db
from app.core.config import FRONTEND_ORIGIN, JWT_EXPIRE_MINUTES
from app.core.security import create_access_token, verify_password
from app.models.entities import User
from app.schemas.auth import AuthenticatedUser, LoginRequest

router = APIRouter(prefix="/auth", tags=["auth"])

# HttpOnly: scripts in the page cannot read it. SameSite: other sites cannot send it.
COOKIE_OPTIONS = {"httponly": True, "samesite": "strict", "secure": FRONTEND_ORIGIN.startswith("https://"), "path": "/"}


@router.post("/login", response_model=AuthenticatedUser)
def login(payload: LoginRequest, response: Response, db: Annotated[Session, Depends(get_db)]) -> User:
    user = db.scalar(select(User).where(User.email == payload.email.lower()))
    if user is None or not verify_password(payload.password, user.password_hash) or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Email o contraseña incorrectos")
    token = create_access_token(user.id)
    response.set_cookie(SESSION_COOKIE, token, max_age=JWT_EXPIRE_MINUTES * 60, **COOKIE_OPTIONS)
    return user


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response) -> None:
    response.delete_cookie(SESSION_COOKIE, **COOKIE_OPTIONS)


@router.get("/me", response_model=AuthenticatedUser)
def me(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    return current_user
