from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.schemas.auth import LOCAL_EMAIL
from app.schemas.suppliers import StrictInput


class UserCreate(BaseModel):
    # The password is kept exactly as typed, so spaces are stripped only in the other fields.
    model_config = ConfigDict(extra="forbid")

    full_name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
    email: Annotated[str, StringConstraints(strip_whitespace=True, to_lower=True, pattern=LOCAL_EMAIL, max_length=255)]
    role: Literal["ADMIN", "OPERATOR", "APPROVER", "AUDITOR"]
    password: str = Field(min_length=12, max_length=128)


class UserUpdate(StrictInput):
    is_active: bool


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    full_name: str
    email: str
    role: str
    is_active: bool
    created_at: datetime


class OrganizationUpdate(StrictInput):
    approval_threshold_eur: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


class OrganizationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    approval_threshold_eur: Decimal


class DashboardSummary(BaseModel):
    drafts: int
    pending_approval: int
    blocked: int
    approved: int
    rejected: int
    pending_bank_accounts: int
    suppliers: int
    active_users: int
    audit_events: int
