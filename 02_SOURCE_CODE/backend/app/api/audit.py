from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_db, require_roles
from app.models.entities import User
from app.schemas.audit import AuditEventListResponse, AuditEventResponse, EntityType
from app.services import audit as audit_service

# Read-only on purpose: there are no endpoints to modify or delete events.
router = APIRouter(prefix="/audit-events", tags=["audit"])


@router.get("", response_model=AuditEventListResponse)
def list_events(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(require_roles("ADMIN", "AUDITOR"))],
    entity_type: EntityType | None = None,
    entity_id: UUID | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> AuditEventListResponse:
    events, total = audit_service.list_events(db, user.organization_id, entity_type, entity_id, limit, offset)
    labels = audit_service.entity_labels(db, events)
    items = [
        AuditEventResponse(
            id=event.id,
            actor_name=event.actor.full_name if event.actor else None,
            event_type=event.event_type,
            entity_type=event.entity_type,
            entity_id=event.entity_id,
            entity_label=labels.get(event.entity_id),
            metadata=event.metadata_json,
            created_at=event.created_at,
        )
        for event in events
    ]
    return AuditEventListResponse(items=items, total=total)
