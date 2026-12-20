from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, get_db, require_roles
from app.models.entities import User
from app.schemas.suppliers import (
    BankAccountCreate,
    BankAccountResponse,
    BankAccountVerification,
    SupplierCreate,
    SupplierListResponse,
    SupplierResponse,
    SupplierUpdate,
)
from app.services import bank_accounts as bank_account_service
from app.services import suppliers as supplier_service

router = APIRouter(prefix="/suppliers", tags=["suppliers"])

Database = Annotated[Session, Depends(get_db)]
AnyUser = Annotated[User, Depends(get_current_user)]
Editor = Annotated[User, Depends(require_roles("ADMIN", "OPERATOR"))]
Approver = Annotated[User, Depends(require_roles("APPROVER"))]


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
def create_supplier(payload: SupplierCreate, db: Database, user: Editor) -> SupplierResponse:
    return SupplierResponse.from_supplier(supplier_service.create_supplier(db, user, payload))


@router.get("/{supplier_id}", response_model=SupplierResponse)
def get_supplier(supplier_id: UUID, db: Database, user: AnyUser) -> SupplierResponse:
    return SupplierResponse.from_supplier(supplier_service.get_supplier(db, user.organization_id, supplier_id))


@router.patch("/{supplier_id}", response_model=SupplierResponse)
def update_supplier(supplier_id: UUID, payload: SupplierUpdate, db: Database, user: Editor) -> SupplierResponse:
    return SupplierResponse.from_supplier(supplier_service.update_supplier(db, user, supplier_id, payload))


@router.get("/{supplier_id}/bank-accounts", response_model=list[BankAccountResponse])
def list_bank_accounts(supplier_id: UUID, db: Database, user: AnyUser) -> list[BankAccountResponse]:
    supplier = supplier_service.get_supplier(db, user.organization_id, supplier_id)
    return [BankAccountResponse.from_account(account) for account in supplier.bank_accounts]


@router.post(
    "/{supplier_id}/bank-accounts", response_model=BankAccountResponse, status_code=status.HTTP_201_CREATED
)
def register_bank_account(
    supplier_id: UUID, payload: BankAccountCreate, db: Database, user: Editor
) -> BankAccountResponse:
    supplier = supplier_service.get_supplier(db, user.organization_id, supplier_id, for_update=True)
    return BankAccountResponse.from_account(bank_account_service.register_account(db, user, supplier, payload))


@router.post("/{supplier_id}/bank-accounts/{account_id}/verification", response_model=BankAccountResponse)
def verify_bank_account(
    supplier_id: UUID, account_id: UUID, payload: BankAccountVerification, db: Database, user: Approver
) -> BankAccountResponse:
    supplier = supplier_service.get_supplier(db, user.organization_id, supplier_id, for_update=True)
    return BankAccountResponse.from_account(
        bank_account_service.verify_account(db, user, supplier, account_id, payload)
    )
