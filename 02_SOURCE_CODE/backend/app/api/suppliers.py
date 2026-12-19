from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, get_db, require_roles
from app.models.entities import User
from app.schemas.suppliers import (
    BankAccountVerification,
    SupplierCreate,
    SupplierListResponse,
    SupplierResponse,
    SupplierUpdate,
)
from app.services import suppliers as supplier_service

router = APIRouter(prefix="/suppliers", tags=["suppliers"])

Database = Annotated[Session, Depends(get_db)]
AnyUser = Annotated[User, Depends(get_current_user)]
Admin = Annotated[User, Depends(require_roles("ADMIN"))]
Verifier = Annotated[User, Depends(require_roles("ADMIN", "APPROVER"))]


@router.get("", response_model=SupplierListResponse)
def list_suppliers(
    db: Database,
    user: AnyUser,
    search: Annotated[str | None, Query(max_length=180)] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> SupplierListResponse:
    suppliers, total = supplier_service.list_suppliers(db, user.organization_id, search, limit, offset)
    return SupplierListResponse(items=[SupplierResponse.from_supplier(item) for item in suppliers], total=total)


@router.post("", response_model=SupplierResponse, status_code=status.HTTP_201_CREATED)
def create_supplier(payload: SupplierCreate, db: Database, user: Admin) -> SupplierResponse:
    return SupplierResponse.from_supplier(supplier_service.create_supplier(db, user, payload))


@router.get("/{supplier_id}", response_model=SupplierResponse)
def get_supplier(supplier_id: UUID, db: Database, user: AnyUser) -> SupplierResponse:
    return SupplierResponse.from_supplier(supplier_service.get_supplier(db, user.organization_id, supplier_id))


@router.patch("/{supplier_id}", response_model=SupplierResponse)
def update_supplier(supplier_id: UUID, payload: SupplierUpdate, db: Database, user: Admin) -> SupplierResponse:
    return SupplierResponse.from_supplier(supplier_service.update_supplier(db, user, supplier_id, payload))


@router.post("/{supplier_id}/verify-bank-account", response_model=SupplierResponse)
def verify_bank_account(
    supplier_id: UUID, payload: BankAccountVerification, db: Database, user: Verifier
) -> SupplierResponse:
    return SupplierResponse.from_supplier(supplier_service.verify_bank_account(db, user, supplier_id, payload))
