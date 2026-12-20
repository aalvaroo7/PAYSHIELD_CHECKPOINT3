from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, get_db
from app.models.entities import User
from app.schemas.administration import DashboardSummary
from app.services import administration as service

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def summary(
    db: Annotated[Session, Depends(get_db)], user: Annotated[User, Depends(get_current_user)]
) -> DashboardSummary:
    return service.get_summary(db, user.organization_id)
