from collections.abc import Sequence
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import ConflictError, DomainError, ForbiddenError, NotFoundError
from app.core.iban import mask_iban
from app.db.tenancy import select_in_organization
from app.models.entities import (
    BLOCKED,
    DRAFT,
    PENDING_APPROVAL,
    PENDING_SECOND_APPROVAL,
    REJECTED,
    VERIFIED,
    Organization,
    PaymentRequest,
    RiskAssessment,
    Supplier,
    User,
)
from app.schemas.payment_requests import PaymentRequestCreate, PaymentRequestUpdate, normalize_invoice_number
from app.services import risk_engine
from app.services.audit import record_audit
from app.services.suppliers import get_supplier

ENTITY_TYPE = "payment_request"
CREATED = "PAYMENT_REQUEST_CREATED"
UPDATED = "PAYMENT_REQUEST_UPDATED"
DUPLICATE = "PAYMENT_REQUEST_DUPLICATE_ATTEMPT"
SUBMITTED = "PAYMENT_REQUEST_SUBMITTED"
ASSESSED = "PAYMENT_REQUEST_ASSESSED"
REASSESSED = "PAYMENT_REQUEST_REASSESSED"
BLOCKED_EVENT = "PAYMENT_REQUEST_BLOCKED"


def list_requests(
    db: Session, organization_id: UUID, status: str | None, supplier_id: UUID | None, limit: int, offset: int
) -> tuple[Sequence[PaymentRequest], int]:
    query = select_in_organization(PaymentRequest, organization_id)
    if status:
        query = query.where(PaymentRequest.status == status)
    if supplier_id:
        query = query.where(PaymentRequest.supplier_id == supplier_id)
    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    page = query.order_by(PaymentRequest.created_at.desc(), PaymentRequest.id).limit(limit).offset(offset)
    return db.scalars(page).all(), total


def get_request(
    db: Session, organization_id: UUID, request_id: UUID, *, for_update: bool = False
) -> PaymentRequest:
    query = select_in_organization(PaymentRequest, organization_id).where(PaymentRequest.id == request_id)
    if for_update:
        query = query.with_for_update().execution_options(populate_existing=True)
    request = db.scalar(query)
    if request is None:
        raise NotFoundError("PAYMENT_REQUEST_NOT_FOUND", "La solicitud no existe.")
    return request


def create_request(db: Session, actor: User, data: PaymentRequestCreate) -> PaymentRequest:
    supplier = _get_active_supplier(db, actor, data.supplier_id)
    now = datetime.now(timezone.utc)
    request = PaymentRequest(
        organization_id=actor.organization_id,
        created_by=actor.id,
        invoice_number_normalized=normalize_invoice_number(data.invoice_number),
        status=DRAFT,
        created_at=now,
        updated_at=now,
        **data.model_dump(),
    )
    _check_dates(request)
    db.add(request)
    _flush_unique(db, actor, supplier.id, request.invoice_number_normalized)
    metadata = {
        "supplier_id": str(supplier.id),
        "invoice_number": request.invoice_number,
        "amount": str(request.amount),
        "beneficiary_iban_masked": mask_iban(request.beneficiary_iban),
    }
    record_audit(db, actor, CREATED, ENTITY_TYPE, request.id, metadata)
    db.commit()
    return request


def update_draft(db: Session, actor: User, request_id: UUID, data: PaymentRequestUpdate) -> PaymentRequest:
    request = _get_own_draft(db, actor, request_id)
    requested = data.model_dump(exclude_unset=True)
    changes = {field: value for field, value in requested.items() if getattr(request, field) != value}
    if not changes:
        return request
    if "supplier_id" in changes:
        _get_active_supplier(db, actor, changes["supplier_id"])
    for field, value in changes.items():
        setattr(request, field, value)
    request.invoice_number_normalized = normalize_invoice_number(request.invoice_number)
    request.updated_at = datetime.now(timezone.utc)
    _check_dates(request)
    _flush_unique(db, actor, request.supplier_id, request.invoice_number_normalized)
    record_audit(db, actor, UPDATED, ENTITY_TYPE, request.id, {"changed_fields": sorted(changes)})
    db.commit()
    db.refresh(request, ["supplier"])
    return request


def submit_request(db: Session, actor: User, request_id: UUID) -> PaymentRequest:
    request = _get_own_draft(db, actor, request_id)
    supplier = _get_active_supplier(db, actor, request.supplier_id, for_update=True)
    request.submitted_at = datetime.now(timezone.utc)
    record_audit(db, actor, SUBMITTED, ENTITY_TYPE, request.id)
    _assess(db, actor, request, supplier, ASSESSED)
    db.commit()
    return request


def reassess_request(db: Session, actor: User, request_id: UUID) -> PaymentRequest:
    """Evaluate a blocked request again, for example after its supplier's account has been verified."""
    request = get_request(db, actor.organization_id, request_id, for_update=True)
    if request.status != BLOCKED:
        raise ConflictError("PAYMENT_REQUEST_NOT_BLOCKED", "Solo se puede reevaluar una solicitud bloqueada.")
    assess_again(db, actor, request)
    db.commit()
    return request


def assess_again(db: Session, actor: User, request: PaymentRequest) -> None:
    """Add a new assessment to the current transaction. `request` must be locked by the caller."""
    supplier = _get_active_supplier(db, actor, request.supplier_id, for_update=True)
    _assess(db, actor, request, supplier, REASSESSED)


def _assess(db: Session, actor: User, request: PaymentRequest, supplier: Supplier, event_type: str) -> None:
    """Store a new assessment and move the request accordingly. Both rows must be locked by the caller."""
    account = supplier.account_with_status(VERIFIED)
    organization = db.get_one(Organization, request.organization_id)
    result = risk_engine.assess(
        beneficiary_fingerprint=request.beneficiary_iban_fingerprint,
        verified_fingerprint=account.iban_fingerprint if account else None,
        amount=request.amount,
        threshold=organization.approval_threshold_eur,
        minimum_approvals=max((item.required_approvals for item in request.assessments), default=1),
    )
    now = datetime.now(timezone.utc)
    assessment = RiskAssessment(
        risk_level=result.risk_level,
        decision=result.decision,
        findings=result.findings,
        required_approvals=result.required_approvals,
        engine_version=risk_engine.ENGINE_VERSION,
        created_at=now,
    )
    request.assessments.insert(0, assessment)
    if result.decision == risk_engine.BLOCK:
        request.status = BLOCKED
    else:
        # The request is immutable, so an approval given before a block is still valid.
        request.status = PENDING_SECOND_APPROVAL if request.decisions else PENDING_APPROVAL
    request.updated_at = now
    metadata = {
        "decision": result.decision,
        "findings": [finding["code"] for finding in result.findings],
        "required_approvals": result.required_approvals,
        "new_status": request.status,
    }
    record_audit(db, actor, event_type, ENTITY_TYPE, request.id, metadata)
    if request.status == BLOCKED:
        record_audit(db, actor, BLOCKED_EVENT, ENTITY_TYPE, request.id, {"findings": metadata["findings"]})


def _get_own_draft(db: Session, actor: User, request_id: UUID) -> PaymentRequest:
    request = get_request(db, actor.organization_id, request_id, for_update=True)
    if request.created_by != actor.id:
        raise ForbiddenError("NOT_REQUEST_CREATOR", "Solo quien creó la solicitud puede modificarla o enviarla.")
    if request.status != DRAFT:
        raise ConflictError("PAYMENT_REQUEST_NOT_DRAFT", "La solicitud ya se ha enviado y no puede modificarse.")
    return request


def _get_active_supplier(db: Session, actor: User, supplier_id: UUID, *, for_update: bool = False) -> Supplier:
    supplier = get_supplier(db, actor.organization_id, supplier_id, for_update=for_update)
    if not supplier.is_active:
        raise ConflictError("SUPPLIER_INACTIVE", "El proveedor está inactivo.")
    return supplier


def _check_dates(request: PaymentRequest) -> None:
    if request.due_date is not None and request.due_date < request.invoice_date:
        raise DomainError("INVALID_DUE_DATE", "El vencimiento no puede ser anterior a la fecha de la factura.")


def _flush_unique(db: Session, actor: User, supplier_id: UUID, invoice_number: str) -> None:
    """R03: the unique index also covers two people registering the same invoice at the same time."""
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        existing_id = db.scalar(
            select(PaymentRequest.id).where(
                PaymentRequest.organization_id == actor.organization_id,
                PaymentRequest.supplier_id == supplier_id,
                PaymentRequest.invoice_number_normalized == invoice_number,
                PaymentRequest.status != REJECTED,
            )
        )
        if existing_id is not None:
            record_audit(db, actor, DUPLICATE, ENTITY_TYPE, existing_id)
            db.commit()
        raise ConflictError(
            "DUPLICATE_PAYMENT_REQUEST", "Ya existe una solicitud de este proveedor con ese número de factura."
        ) from exc
