from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.entities import AuditLog, User


def record_audit(
    db: Session, actor: User, action: str, entity_type: str, entity_id: UUID, metadata: dict | None = None
) -> None:
    """Add an audit event to the current transaction. Never pass passwords, tokens or full IBANs."""
    db.add(
        AuditLog(
            organization_id=actor.organization_id,
            actor_user_id=actor.id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            metadata_json=metadata or {},
            created_at=datetime.now(timezone.utc),
        )
    )
