from collections.abc import Sequence
from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import ConflictError, ForbiddenError, NotFoundError
from app.core.security import hash_password
from app.db.tenancy import select_in_organization
from app.models.entities import (
    APPROVED,
    BLOCKED,
    DRAFT,
    PENDING_APPROVAL,
    PENDING_SECOND_APPROVAL,
    PENDING_VERIFICATION,
    REJECTED,
    AuditEvent,
    Organization,
    PaymentRequest,
    Supplier,
    SupplierBankAccount,
    User,
)
from app.schemas.administration import DashboardSummary, UserCreate
from app.services.audit import record_audit

USER = "user"
ORGANIZATION = "organization"


def list_users(db: Session, organization_id: UUID) -> Sequence[User]:
    return db.scalars(select_in_organization(User, organization_id).order_by(User.full_name, User.id)).all()


def create_user(db: Session, actor: User, data: UserCreate) -> User:
    user = User(
        organization_id=actor.organization_id,
        full_name=data.full_name,
        email=data.email,
        password_hash=hash_password(data.password),
        role=data.role,
        is_active=True,
        created_at=datetime.now(timezone.utc),
    )
    db.add(user)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        # The email may belong to another organization: the message does not say where it is used.
        raise ConflictError("EMAIL_NOT_AVAILABLE", "That email is not available.") from exc
    record_audit(db, actor, "USER_CREATED", USER, user.id, {"role": user.role})
    db.commit()
    return user


def set_user_active(db: Session, actor: User, user_id: UUID, is_active: bool) -> User:
    user = db.scalar(select_in_organization(User, actor.organization_id).where(User.id == user_id).with_for_update())
    if user is None:
        raise NotFoundError("USER_NOT_FOUND", "The user does not exist.")
    if user.id == actor.id:
        # It also guarantees that the organization is not left without administrators.
        raise ForbiddenError("SELF_DEACTIVATION_NOT_ALLOWED", "You cannot change the status of your own account.")
    if user.is_active != is_active:
        user.is_active = is_active
        record_audit(db, actor, "USER_REACTIVATED" if is_active else "USER_DEACTIVATED", USER, user.id)
        db.commit()
    return user


def get_organization(db: Session, organization_id: UUID) -> Organization:
    return db.get_one(Organization, organization_id)


def set_threshold(db: Session, actor: User, threshold: Decimal) -> Organization:
    organization = db.get_one(Organization, actor.organization_id, with_for_update=True)
    previous = organization.approval_threshold_eur
    if previous != threshold:
        organization.approval_threshold_eur = threshold
        metadata = {"previous_threshold": str(previous), "new_threshold": f"{threshold:.2f}"}
        record_audit(db, actor, "APPROVAL_THRESHOLD_CHANGED", ORGANIZATION, organization.id, metadata)
        db.commit()
    return organization


def get_summary(db: Session, organization_id: UUID) -> DashboardSummary:
    def count(model, *conditions) -> int:
        query = select(func.count()).select_from(model).where(model.organization_id == organization_id, *conditions)
        return db.scalar(query) or 0

    by_status = dict(
        db.execute(
            select(PaymentRequest.status, func.count())
            .where(PaymentRequest.organization_id == organization_id)
            .group_by(PaymentRequest.status)
        )
        .tuples()
        .all()
    )
    pending_accounts = db.scalar(
        select(func.count())
        .select_from(SupplierBankAccount)
        .join(Supplier, Supplier.id == SupplierBankAccount.supplier_id)
        .where(Supplier.organization_id == organization_id, SupplierBankAccount.status == PENDING_VERIFICATION)
    )
    return DashboardSummary(
        drafts=by_status.get(DRAFT, 0),
        pending_approval=by_status.get(PENDING_APPROVAL, 0) + by_status.get(PENDING_SECOND_APPROVAL, 0),
        blocked=by_status.get(BLOCKED, 0),
        approved=by_status.get(APPROVED, 0),
        rejected=by_status.get(REJECTED, 0),
        pending_bank_accounts=pending_accounts or 0,
        suppliers=count(Supplier),
        active_users=count(User, User.is_active.is_(True)),
        audit_events=count(AuditEvent),
    )
