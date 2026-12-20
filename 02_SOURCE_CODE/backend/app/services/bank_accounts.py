from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.errors import ConflictError, ForbiddenError, NotFoundError
from app.core.iban import mask_iban
from app.models.entities import PENDING_VERIFICATION, SUPERSEDED, VERIFIED, Supplier, SupplierBankAccount, User
from app.schemas.suppliers import BankAccountCreate, BankAccountVerification
from app.services.audit import record_audit

ENTITY_TYPE = "supplier_bank_account"
REGISTERED = "BANK_ACCOUNT_REGISTERED"
RESULT_EVENTS = {"VERIFIED": "BANK_ACCOUNT_VERIFIED", "REJECTED": "BANK_ACCOUNT_REJECTED"}


def add_pending_account(db: Session, actor: User, supplier: Supplier, data: BankAccountCreate) -> SupplierBankAccount:
    """Add the account to the current transaction. The active account, if any, remains the reference."""
    account = SupplierBankAccount(
        account_holder=data.account_holder,
        iban=data.iban,
        status=PENDING_VERIFICATION,
        requested_by=actor.id,
        requested_at=datetime.now(timezone.utc),
    )
    supplier.bank_accounts.insert(0, account)
    db.flush()
    metadata = {"supplier_id": str(supplier.id), "iban_masked": mask_iban(account.iban)}
    record_audit(db, actor, REGISTERED, ENTITY_TYPE, account.id, metadata)
    return account


def register_account(db: Session, actor: User, supplier: Supplier, data: BankAccountCreate) -> SupplierBankAccount:
    """Register a first account or request a change. `supplier` must be locked by the caller."""
    if supplier.account_with_status(PENDING_VERIFICATION) is not None:
        raise ConflictError(
            "BANK_ACCOUNT_CHANGE_PENDING", "Ya hay una cuenta pendiente. Debe verificarse o rechazarse antes."
        )
    account = add_pending_account(db, actor, supplier, data)
    db.commit()
    return account


def verify_account(
    db: Session, actor: User, supplier: Supplier, account_id: UUID, data: BankAccountVerification
) -> SupplierBankAccount:
    """Record the actor's statement about the account. PayShield does not contact the bank.

    `supplier` must be locked by the caller.
    """
    account = next((item for item in supplier.bank_accounts if item.id == account_id), None)
    if account is None:
        raise NotFoundError("BANK_ACCOUNT_NOT_FOUND", "La cuenta bancaria no existe.")
    if account.status != PENDING_VERIFICATION:
        raise ConflictError("BANK_ACCOUNT_NOT_PENDING", "La cuenta bancaria ya no está pendiente de verificación.")
    if account.requested_by == actor.id:
        raise ForbiddenError(
            "SELF_VERIFICATION_NOT_ALLOWED", "Otra persona debe verificar la cuenta bancaria que has registrado."
        )
    metadata = {
        "supplier_id": str(supplier.id),
        "iban_masked": mask_iban(account.iban),
        "verification_method": data.verification_method,
    }
    previous = supplier.account_with_status(VERIFIED)
    if data.result == VERIFIED and previous is not None:
        previous.status = SUPERSEDED
        # Flushed first: the database allows a single VERIFIED account per supplier.
        db.flush()
        metadata["superseded_account_id"] = str(previous.id)
    account.status = data.result
    account.verified_by = actor.id
    account.verified_at = datetime.now(timezone.utc)
    account.verification_method = data.verification_method
    account.verification_note = data.note
    record_audit(db, actor, RESULT_EVENTS[data.result], ENTITY_TYPE, account.id, metadata)
    db.commit()
    return account
