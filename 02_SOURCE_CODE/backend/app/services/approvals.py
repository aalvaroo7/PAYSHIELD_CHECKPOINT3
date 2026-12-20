from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.errors import ConflictError, ForbiddenError
from app.models.entities import (
    APPROVED,
    BLOCKED,
    PENDING_APPROVAL,
    PENDING_SECOND_APPROVAL,
    REJECTED,
    ApprovalDecision,
    PaymentRequest,
    User,
)
from app.services.audit import record_audit
from app.services.payment_requests import ENTITY_TYPE, assess_again, get_request

APPROVAL_EVENT = "PAYMENT_REQUEST_APPROVED"
REJECTION_EVENT = "PAYMENT_REQUEST_REJECTED"
PENDING = {PENDING_APPROVAL, PENDING_SECOND_APPROVAL}


def approve_request(db: Session, actor: User, request_id: UUID, note: str | None) -> PaymentRequest:
    """Record one approval. The request is evaluated again first: its supplier's account may have changed."""
    request = get_request(db, actor.organization_id, request_id, for_update=True)
    if request.status == BLOCKED:
        raise ConflictError("PAYMENT_REQUEST_BLOCKED", "La solicitud está bloqueada y no puede aprobarse.")
    _check_can_decide(actor, request, PENDING)
    assess_again(db, actor, request)
    if request.status == BLOCKED:
        # The block must be kept even though the approval is refused.
        db.commit()
        raise ConflictError(
            "PAYMENT_REQUEST_BLOCKED",
            "La cuenta del proveedor ha cambiado desde el envío. La solicitud ha quedado bloqueada.",
        )
    _add_decision(request, actor, APPROVED, note)
    required = request.assessments[0].required_approvals
    request.status = APPROVED if len(request.decisions) >= required else PENDING_SECOND_APPROVAL
    metadata = {"approval": len(request.decisions), "required_approvals": required, "new_status": request.status}
    record_audit(db, actor, APPROVAL_EVENT, ENTITY_TYPE, request.id, metadata)
    db.commit()
    return request


def reject_request(db: Session, actor: User, request_id: UUID, reason: str) -> PaymentRequest:
    """Blocked requests can be rejected too: otherwise one with a mistyped IBAN could never be corrected."""
    request = get_request(db, actor.organization_id, request_id, for_update=True)
    _check_can_decide(actor, request, PENDING | {BLOCKED})
    metadata = {"previous_status": request.status, "new_status": REJECTED}
    _add_decision(request, actor, REJECTED, reason)
    request.status = REJECTED
    record_audit(db, actor, REJECTION_EVENT, ENTITY_TYPE, request.id, metadata)
    db.commit()
    return request


def _check_can_decide(actor: User, request: PaymentRequest, allowed_statuses: set[str]) -> None:
    if request.status not in allowed_statuses:
        raise ConflictError("PAYMENT_REQUEST_NOT_PENDING", "La solicitud no está pendiente de una decisión.")
    if request.created_by == actor.id:
        raise ForbiddenError("SELF_APPROVAL_NOT_ALLOWED", "No puedes decidir sobre una solicitud que has creado.")
    if any(decision.approver_id == actor.id for decision in request.decisions):
        raise ConflictError("ALREADY_DECIDED", "Ya has aprobado esta solicitud. Debe decidir otra persona.")


def _add_decision(request: PaymentRequest, actor: User, decision: str, reason: str | None) -> None:
    now = datetime.now(timezone.utc)
    request.decisions.append(ApprovalDecision(approver=actor, decision=decision, reason=reason, decided_at=now))
    request.updated_at = now
