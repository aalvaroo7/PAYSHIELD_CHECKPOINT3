from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, get_db, require_roles
from app.models.entities import User
from app.schemas.payment_requests import (
    ApprovalInput,
    PaymentRequestCreate,
    PaymentRequestListResponse,
    PaymentRequestResponse,
    PaymentRequestUpdate,
    RejectionInput,
    Status,
)
from app.services import approvals
from app.services import payment_requests as service

router = APIRouter(prefix="/payment-requests", tags=["payment-requests"])

Database = Annotated[Session, Depends(get_db)]
AnyUser = Annotated[User, Depends(get_current_user)]
Requester = Annotated[User, Depends(require_roles("ADMIN", "OPERATOR"))]
Approver = Annotated[User, Depends(require_roles("APPROVER"))]


@router.get("", response_model=PaymentRequestListResponse)
def list_requests(
    db: Database,
    user: AnyUser,
    request_status: Annotated[Status | None, Query(alias="status")] = None,
    supplier_id: UUID | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> PaymentRequestListResponse:
    requests, total = service.list_requests(db, user.organization_id, request_status, supplier_id, limit, offset)
    return PaymentRequestListResponse(
        items=[PaymentRequestResponse.from_request(item) for item in requests], total=total
    )


@router.post("", response_model=PaymentRequestResponse, status_code=status.HTTP_201_CREATED)
def create_request(payload: PaymentRequestCreate, db: Database, user: Requester) -> PaymentRequestResponse:
    return PaymentRequestResponse.from_request(service.create_request(db, user, payload))


@router.get("/{request_id}", response_model=PaymentRequestResponse)
def get_request(request_id: UUID, db: Database, user: AnyUser) -> PaymentRequestResponse:
    return PaymentRequestResponse.from_request(service.get_request(db, user.organization_id, request_id))


@router.patch("/{request_id}", response_model=PaymentRequestResponse)
def update_draft(
    request_id: UUID, payload: PaymentRequestUpdate, db: Database, user: Requester
) -> PaymentRequestResponse:
    return PaymentRequestResponse.from_request(service.update_draft(db, user, request_id, payload))


@router.post("/{request_id}/submit", response_model=PaymentRequestResponse)
def submit_request(request_id: UUID, db: Database, user: Requester) -> PaymentRequestResponse:
    return PaymentRequestResponse.from_request(service.submit_request(db, user, request_id))


@router.post("/{request_id}/reassess", response_model=PaymentRequestResponse)
def reassess_request(request_id: UUID, db: Database, user: Requester) -> PaymentRequestResponse:
    return PaymentRequestResponse.from_request(service.reassess_request(db, user, request_id))


@router.post("/{request_id}/approve", response_model=PaymentRequestResponse)
def approve_request(
    request_id: UUID, payload: ApprovalInput, db: Database, user: Approver
) -> PaymentRequestResponse:
    return PaymentRequestResponse.from_request(approvals.approve_request(db, user, request_id, payload.note))


@router.post("/{request_id}/reject", response_model=PaymentRequestResponse)
def reject_request(
    request_id: UUID, payload: RejectionInput, db: Database, user: Approver
) -> PaymentRequestResponse:
    return PaymentRequestResponse.from_request(approvals.reject_request(db, user, request_id, payload.reason))
