from collections.abc import Sequence
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import ConflictError, ForbiddenError, NotFoundError
from app.core.iban import mask_iban
from app.db.tenancy import select_in_organization
from app.models.entities import AuditLog, Supplier, User
from app.schemas.suppliers import BankAccountVerification, SupplierCreate, SupplierUpdate
from app.services.audit import record_audit

ENTITY_TYPE = "supplier"
CREATED = "SUPPLIER_CREATED"
UPDATED = "SUPPLIER_UPDATED"
BANK_ACCOUNT_CHANGED = "SUPPLIER_BANK_ACCOUNT_CHANGED"
BANK_ACCOUNT_VERIFIED = "SUPPLIER_BANK_ACCOUNT_VERIFIED"
BANK_FIELDS = {"bank_account_holder", "bank_iban"}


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
        query = query.with_for_update()
    supplier = db.scalar(query)
    if supplier is None:
        raise NotFoundError("SUPPLIER_NOT_FOUND", "El proveedor no existe.")
    return supplier


def create_supplier(db: Session, actor: User, data: SupplierCreate) -> Supplier:
    now = datetime.now(timezone.utc)
    supplier = Supplier(
        organization_id=actor.organization_id, is_active=True, created_at=now, updated_at=now, **data.model_dump()
    )
    db.add(supplier)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError("SUPPLIER_CODE_EXISTS", "Ya existe un proveedor con ese código.") from exc
    metadata = {"supplier_code": supplier.supplier_code, "bank_iban_masked": mask_iban(supplier.bank_iban)}
    record_audit(db, actor, CREATED, ENTITY_TYPE, supplier.id, metadata)
    db.commit()
    return supplier


def update_supplier(db: Session, actor: User, supplier_id: UUID, data: SupplierUpdate) -> Supplier:
    supplier = get_supplier(db, actor.organization_id, supplier_id, for_update=True)
    requested = data.model_dump(exclude_unset=True)
    changes = {field: value for field, value in requested.items() if getattr(supplier, field) != value}
    if not changes:
        return supplier

    action = UPDATED
    metadata: dict = {"changed_fields": sorted(changes)}
    if BANK_FIELDS & changes.keys():
        # A previous verification says nothing about the new account details.
        action = BANK_ACCOUNT_CHANGED
        metadata["previous_bank_iban_masked"] = mask_iban(supplier.bank_iban)
        metadata["new_bank_iban_masked"] = mask_iban(changes.get("bank_iban", supplier.bank_iban))
        metadata["previously_verified"] = supplier.bank_verified_at is not None
        supplier.bank_verified_at = None
        supplier.bank_verified_by = None
        supplier.bank_verification_note = None
    for field, value in changes.items():
        setattr(supplier, field, value)
    supplier.updated_at = datetime.now(timezone.utc)
    record_audit(db, actor, action, ENTITY_TYPE, supplier.id, metadata)
    db.commit()
    return supplier


def verify_bank_account(db: Session, actor: User, supplier_id: UUID, data: BankAccountVerification) -> Supplier:
    """Record the actor's statement that the account was checked. PayShield does not contact the bank."""
    supplier = get_supplier(db, actor.organization_id, supplier_id, for_update=True)
    if supplier.bank_verified_at is not None:
        raise ConflictError("BANK_ACCOUNT_ALREADY_VERIFIED", "La cuenta bancaria ya está verificada.")
    if _last_bank_account_editor(db, supplier) == actor.id:
        raise ForbiddenError(
            "SELF_VERIFICATION_NOT_ALLOWED", "Otra persona debe verificar la cuenta bancaria que has registrado."
        )
    now = datetime.now(timezone.utc)
    supplier.bank_verified_at = now
    supplier.bank_verified_by = actor.id
    supplier.bank_verification_note = data.note
    supplier.updated_at = now
    metadata = {
        "verification_method": data.verification_method,
        "bank_iban_masked": mask_iban(supplier.bank_iban),
    }
    record_audit(db, actor, BANK_ACCOUNT_VERIFIED, ENTITY_TYPE, supplier.id, metadata)
    db.commit()
    return supplier


def _last_bank_account_editor(db: Session, supplier: Supplier) -> UUID | None:
    """The suppliers table does not store who registered the account, but the audit log does."""
    event = db.scalar(
        select_in_organization(AuditLog, supplier.organization_id)
        .where(
            AuditLog.entity_type == ENTITY_TYPE,
            AuditLog.entity_id == supplier.id,
            AuditLog.action.in_([CREATED, BANK_ACCOUNT_CHANGED]),
        )
        .order_by(AuditLog.created_at.desc())
        .limit(1)
    )
    return event.actor_user_id if event else None
