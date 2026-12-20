from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, field_validator

from app.core.iban import mask_iban, normalize_iban
from app.models.entities import PENDING_VERIFICATION, VERIFIED, Supplier, SupplierBankAccount
from app.schemas.auth import LOCAL_EMAIL

Name = Annotated[str, Field(min_length=1, max_length=180)]
TaxId = Annotated[str, Field(min_length=1, max_length=40)]
ContactEmail = Annotated[str, Field(pattern=LOCAL_EMAIL, max_length=255)]
ContactPhone = Annotated[str, Field(min_length=1, max_length=40)]
Iban = Annotated[str, Field(max_length=50), AfterValidator(normalize_iban)]


class StrictInput(BaseModel):
    # Unknown fields (organization_id, status...) are rejected instead of silently ignored.
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class BankAccountCreate(StrictInput):
    account_holder: Name
    iban: Iban


class SupplierCreate(StrictInput):
    supplier_code: str = Field(min_length=1, max_length=40)
    legal_name: Name
    tax_id: TaxId | None = None
    contact_email: ContactEmail | None = None
    contact_phone: ContactPhone | None = None
    bank_account: BankAccountCreate | None = None


class SupplierUpdate(StrictInput):
    """Partial update: only the fields present in the request are modified. Accounts have their own workflow."""

    legal_name: Name | None = None
    tax_id: TaxId | None = None
    contact_email: ContactEmail | None = None
    contact_phone: ContactPhone | None = None
    is_active: bool | None = None

    @field_validator("legal_name", "is_active")
    @classmethod
    def reject_explicit_null(cls, value):
        if value is None:
            raise ValueError("Este campo no puede quedar vacío.")
        return value


class BankAccountVerification(StrictInput):
    result: Literal["VERIFIED", "REJECTED"]
    verification_method: Literal["KNOWN_CONTACT_CHANNEL", "PHONE_CALL", "IN_PERSON"]
    note: str = Field(min_length=1, max_length=1000)


class BankAccountResponse(BaseModel):
    id: UUID
    account_holder: str
    iban_masked: str
    status: str
    requested_by: UUID | None
    requested_at: datetime
    verified_by: UUID | None
    verified_at: datetime | None
    verification_method: str | None
    verification_note: str | None

    @classmethod
    def from_account(cls, account: SupplierBankAccount) -> "BankAccountResponse":
        return cls(
            id=account.id,
            account_holder=account.account_holder,
            iban_masked=mask_iban(account.iban),
            status=account.status,
            requested_by=account.requested_by,
            requested_at=account.requested_at,
            verified_by=account.verified_by,
            verified_at=account.verified_at,
            verification_method=account.verification_method,
            verification_note=account.verification_note,
        )


class SupplierResponse(BaseModel):
    id: UUID
    supplier_code: str
    legal_name: str
    tax_id: str | None
    contact_email: str | None
    contact_phone: str | None
    is_active: bool
    active_account: BankAccountResponse | None
    pending_account: BankAccountResponse | None

    @classmethod
    def from_supplier(cls, supplier: Supplier) -> "SupplierResponse":
        active = supplier.account_with_status(VERIFIED)
        pending = supplier.account_with_status(PENDING_VERIFICATION)
        return cls(
            id=supplier.id,
            supplier_code=supplier.supplier_code,
            legal_name=supplier.legal_name,
            tax_id=supplier.tax_id,
            contact_email=supplier.contact_email,
            contact_phone=supplier.contact_phone,
            is_active=supplier.is_active,
            active_account=BankAccountResponse.from_account(active) if active else None,
            pending_account=BankAccountResponse.from_account(pending) if pending else None,
        )


class SupplierListResponse(BaseModel):
    items: list[SupplierResponse]
    total: int
