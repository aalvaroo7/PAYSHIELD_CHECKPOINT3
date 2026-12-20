from collections.abc import Sequence
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, require_roles
from app.models.entities import User
from app.schemas.administration import UserCreate, UserResponse, UserUpdate
from app.services import administration as service

router = APIRouter(prefix="/users", tags=["users"])

Database = Annotated[Session, Depends(get_db)]
Admin = Annotated[User, Depends(require_roles("ADMIN"))]


@router.get("", response_model=list[UserResponse])
def list_users(db: Database, user: Admin) -> Sequence[User]:
    return service.list_users(db, user.organization_id)


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreate, db: Database, user: Admin) -> User:
    return service.create_user(db, user, payload)


@router.patch("/{user_id}", response_model=UserResponse)
def update_user(user_id: UUID, payload: UserUpdate, db: Database, user: Admin) -> User:
    return service.set_user_active(db, user, user_id, payload.is_active)
