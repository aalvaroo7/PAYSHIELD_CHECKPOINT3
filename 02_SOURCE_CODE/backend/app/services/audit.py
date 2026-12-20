from collections.abc import Sequence
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db.tenancy import select_in_organization
from app.models.entities import AuditEvent, Organization, PaymentRequest, Supplier, SupplierBankAccount, User


def record_audit(
    db: Session, actor: User, event_type: str, entity_type: str, entity_id: UUID, metadata: dict | None = None
) -> None:
    """Add an audit event to the current transaction. Never pass passwords, tokens or full IBANs."""
    db.add(
        AuditEvent(
            organization_id=actor.organization_id,
            actor_user_id=actor.id,
            event_type=event_type,
            entity_type=entity_type,
            entity_id=entity_id,
            metadata_json=metadata or {},
            created_at=datetime.now(timezone.utc),
        )
    )


def list_events(
    db: Session, organization_id: UUID, entity_type: str | None, entity_id: UUID | None, limit: int, offset: int
) -> tuple[Sequence[AuditEvent], int]:
    query = select_in_organization(AuditEvent, organization_id)
    if entity_type:
        query = query.where(AuditEvent.entity_type == entity_type)
    if entity_id:
        query = query.where(AuditEvent.entity_id == entity_id)
    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    page = query.order_by(AuditEvent.created_at.desc(), AuditEvent.id).limit(limit).offset(offset)
    return db.scalars(page).all(), total


def entity_labels(db: Session, events: Sequence[AuditEvent]) -> dict[UUID, str]:
    """Readable names of the entities in a page of events, with at most one query per entity type."""
    queries = {
        "supplier": select(Supplier.id, Supplier.legal_name),
        "supplier_bank_account": select(SupplierBankAccount.id, Supplier.legal_name).join(
            Supplier, Supplier.id == SupplierBankAccount.supplier_id
        ),
        "payment_request": select(PaymentRequest.id, PaymentRequest.invoice_number),
        "user": select(User.id, User.full_name),
        "organization": select(Organization.id, Organization.name),
    }
    labels: dict[UUID, str] = {}
    for entity_type, query in queries.items():
        ids = {event.entity_id for event in events if event.entity_type == entity_type}
        if ids:
            id_column = query.selected_columns[0]
            labels.update(db.execute(query.where(id_column.in_(ids))).tuples().all())
    return labels
