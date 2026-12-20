import re
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, field_validator

from app.core.iban import mask_iban
from app.models.entities import PaymentRequest
from app.schemas.suppliers import Iban, StrictInput

Status = Literal["DRAFT", "BLOCKED", "PENDING_APPROVAL", "PENDING_SECOND_APPROVAL", "APPROVED", "REJECTED"]


def normalize_invoice_number(value: str) -> str:
    """Ignore case, spaces and punctuation, so that "F-2026/001" and "f2026 001" are the same invoice."""
    return re.sub(r"[\W_]", "", value).upper()


def require_alphanumeric(value: str) -> str:
    if not normalize_invoice_number(value):
        raise ValueError("El número de factura debe contener letras o números.")
    return value


InvoiceNumber = Annotated[str, Field(min_length=1, max_length=80), AfterValidator(require_alphanumeric)]
Amount = Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=2)]
Description = Annotated[str, Field(max_length=1000)]


class PaymentRequestCreate(StrictInput):
    supplier_id: UUID
    invoice_number: InvoiceNumber
    amount: Amount
    currency: Literal["EUR"]
    invoice_date: date
    due_date: date | None = None
    beneficiary_iban: Iban
    description: Description | None = None


class PaymentRequestUpdate(StrictInput):
    """Partial update of a draft: only the fields present in the request are modified."""

    supplier_id: UUID | None = None
    invoice_number: InvoiceNumber | None = None
    amount: Amount | None = None
    invoice_date: date | None = None
    due_date: date | None = None
    beneficiary_iban: Iban | None = None
    description: Description | None = None

    @field_validator("supplier_id", "invoice_number", "amount", "invoice_date", "beneficiary_iban")
    @classmethod
    def reject_explicit_null(cls, value):
        if value is None:
            raise ValueError("Este campo no puede quedar vacío.")
        return value


class ApprovalInput(StrictInput):
    note: Description | None = None


class RejectionInput(StrictInput):
    reason: str = Field(min_length=1, max_length=1000)


class Finding(BaseModel):
    rule: str
    code: str
    severity: str
    description: str


class AssessmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    risk_level: str
    decision: str
    findings: list[Finding]
    required_approvals: int
    engine_version: str
    created_at: datetime


class DecisionResponse(BaseModel):
    approver_id: UUID
    approver_name: str
    decision: str
    reason: str | None
    decided_at: datetime


class PaymentRequestResponse(BaseModel):
    id: UUID
    supplier_id: UUID
    supplier_name: str
    invoice_number: str
    amount: Decimal
    currency: str
    invoice_date: date
    due_date: date | None
    beneficiary_iban_masked: str
    description: str | None
    status: str
    created_by: UUID
    created_by_name: str
    created_at: datetime
    submitted_at: datetime | None
    # Most recent first. Empty while the request is a draft.
    assessments: list[AssessmentResponse]
    decisions: list[DecisionResponse]

    @classmethod
    def from_request(cls, request: PaymentRequest) -> "PaymentRequestResponse":
        return cls(
            id=request.id,
            supplier_id=request.supplier_id,
            supplier_name=request.supplier.legal_name,
            invoice_number=request.invoice_number,
            amount=request.amount,
            currency=request.currency,
            invoice_date=request.invoice_date,
            due_date=request.due_date,
            beneficiary_iban_masked=mask_iban(request.beneficiary_iban),
            description=request.description,
            status=request.status,
            created_by=request.created_by,
            created_by_name=request.creator.full_name,
            created_at=request.created_at,
            submitted_at=request.submitted_at,
            assessments=[AssessmentResponse.model_validate(item) for item in request.assessments],
            decisions=[
                DecisionResponse(
                    approver_id=item.approver_id,
                    approver_name=item.approver.full_name,
                    decision=item.decision,
                    reason=item.reason,
                    decided_at=item.decided_at,
                )
                for item in request.decisions
            ],
        )


class PaymentRequestListResponse(BaseModel):
    items: list[PaymentRequestResponse]
    total: int
