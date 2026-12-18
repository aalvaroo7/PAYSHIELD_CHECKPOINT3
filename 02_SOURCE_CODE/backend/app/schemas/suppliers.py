from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, field_validator

from app.core.iban import mask_iban, normalize_iban
from app.models.entities import Supplier
from app.schemas.auth import LOCAL_EMAIL

Name = Annotated[str, Field(min_length=1, max_length=180)]
ContactEmail = Annotated[str, Field(pattern=LOCAL_EMAIL, max_length=255)]
Iban = Annotated[str, Field(max_length=50), AfterValidator(normalize_iban)]


class SupplierInput(BaseModel):
    # Unknown fields (organization_id, bank_verified...) are rejected instead of silently ignored.
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class SupplierCreate(SupplierInput):
    supplier_code: str = Field(min_length=1, max_length=40)
    legal_name: Name
    contact_email: ContactEmail | None = None
    bank_account_holder: Name
    bank_iban: Iban


class SupplierUpdate(SupplierInput):
    """Partial update: only the fields present in the request are modified."""

    legal_name: Name | None = None
    contact_email: ContactEmail | None = None
    bank_account_holder: Name | None = None
    bank_iban: Iban | None = None
    is_active: bool | None = None

    @field_validator("legal_name", "bank_account_holder", "bank_iban", "is_active")
    @classmethod
    def reject_explicit_null(cls, value):
        if value is None:
            raise ValueError("Este campo no puede quedar vacío.")
        return value


class BankAccountVerification(SupplierInput):
    verification_method: Literal["KNOWN_CONTACT_CHANNEL"]
    note: str = Field(min_length=1, max_length=1000)


class SupplierResponse(BaseModel):
    id: UUID
    supplier_code: str
    legal_name: str
    contact_email: str | None
    bank_account_holder: str
    bank_iban_masked: str
    bank_verified: bool
    bank_verified_at: datetime | None
    is_active: bool

    @classmethod
    def from_supplier(cls, supplier: Supplier) -> "SupplierResponse":
        return cls(
            id=supplier.id,
            supplier_code=supplier.supplier_code,
            legal_name=supplier.legal_name,
            contact_email=supplier.contact_email,
            bank_account_holder=supplier.bank_account_holder,
            bank_iban_masked=mask_iban(supplier.bank_iban),
            bank_verified=supplier.bank_verified_at is not None,
            bank_verified_at=supplier.bank_verified_at,
            is_active=supplier.is_active,
        )


class SupplierListResponse(BaseModel):
    items: list[SupplierResponse]
    total: int
