from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, require_roles
from app.models.entities import Organization, User
from app.schemas.administration import OrganizationResponse, OrganizationUpdate
from app.services import administration as service

router = APIRouter(prefix="/organization", tags=["organization"])

Database = Annotated[Session, Depends(get_db)]
Admin = Annotated[User, Depends(require_roles("ADMIN"))]


@router.get("", response_model=OrganizationResponse)
def get_organization(db: Database, user: Admin) -> Organization:
    return service.get_organization(db, user.organization_id)


@router.patch("", response_model=OrganizationResponse)
def update_organization(payload: OrganizationUpdate, db: Database, user: Admin) -> Organization:
    return service.set_threshold(db, user, payload.approval_threshold_eur)
