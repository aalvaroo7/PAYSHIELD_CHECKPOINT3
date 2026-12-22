from collections.abc import Sequence
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import ConflictError, NotFoundError
from app.db.tenancy import select_in_organization
from app.models.entities import Supplier, User
from app.schemas.suppliers import SupplierCreate, SupplierUpdate
from app.services.audit import record_audit
from app.services.bank_accounts import add_pending_account

ENTITY_TYPE = "supplier"
CREATED = "SUPPLIER_CREATED"
UPDATED = "SUPPLIER_UPDATED"


def list_suppliers(
    db: Session, organization_id: UUID, search: str | None, limit: int, offset: int
) -> tuple[Sequence[Supplier], int]:
    query = select_in_organization(Supplier, organization_id)
    if search:
        query = query.where(
            or_(
                Supplier.legal_name.icontains(search, autoescape=True),
                Supplier.supplier_code.icontains(search, autoescape=True),
            )
        )
    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    page = query.order_by(Supplier.legal_name, Supplier.id).limit(limit).offset(offset)
    return db.scalars(page).all(), total


def get_supplier(db: Session, organization_id: UUID, supplier_id: UUID, *, for_update: bool = False) -> Supplier:
    query = select_in_organization(Supplier, organization_id).where(Supplier.id == supplier_id)
    if for_update:
        # Reload what the session already had: it may have changed before the lock was acquired.
        query = query.with_for_update().execution_options(populate_existing=True)
    supplier = db.scalar(query)
    if supplier is None:
        raise NotFoundError("SUPPLIER_NOT_FOUND", "The supplier does not exist.")
    return supplier


def create_supplier(db: Session, actor: User, data: SupplierCreate) -> Supplier:
    now = datetime.now(timezone.utc)
    supplier = Supplier(
        organization_id=actor.organization_id,
        is_active=True,
        created_at=now,
        updated_at=now,
        **data.model_dump(exclude={"bank_account"}),
    )
    db.add(supplier)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError("SUPPLIER_CODE_EXISTS", "A supplier with that code already exists.") from exc
    record_audit(db, actor, CREATED, ENTITY_TYPE, supplier.id, {"supplier_code": supplier.supplier_code})
    if data.bank_account is not None:
        add_pending_account(db, actor, supplier, data.bank_account)
    db.commit()
    return supplier


def update_supplier(db: Session, actor: User, supplier_id: UUID, data: SupplierUpdate) -> Supplier:
    supplier = get_supplier(db, actor.organization_id, supplier_id, for_update=True)
    requested = data.model_dump(exclude_unset=True)
    changes = {field: value for field, value in requested.items() if getattr(supplier, field) != value}
    if not changes:
        return supplier
    for field, value in changes.items():
        setattr(supplier, field, value)
    supplier.updated_at = datetime.now(timezone.utc)
    record_audit(db, actor, UPDATED, ENTITY_TYPE, supplier.id, {"changed_fields": sorted(changes)})
    db.commit()
    return supplier
