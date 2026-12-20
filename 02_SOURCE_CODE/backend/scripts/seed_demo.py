from datetime import date, datetime, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.db.tenancy import select_in_organization
from app.models.entities import Organization, PaymentRequest, Supplier, User
from app.schemas.payment_requests import PaymentRequestCreate, normalize_invoice_number
from app.schemas.suppliers import BankAccountCreate, BankAccountVerification, SupplierCreate
from app.services.approvals import approve_request, reject_request
from app.services.bank_accounts import verify_account
from app.services.payment_requests import create_request, submit_request
from app.services.suppliers import create_supplier

DEMO_PASSWORD = "DemoPassword-OnlyForLocal"


def get_or_create_organization(db: Session, name: str) -> Organization:
    organization = db.scalar(select(Organization).where(Organization.name == name))
    if organization is None:
        organization = Organization(name=name, created_at=datetime.now(timezone.utc))
        db.add(organization)
        db.flush()
    return organization


def get_or_create_user(db: Session, organization: Organization, full_name: str, email: str, role: str) -> User:
    user = db.scalar(select(User).where(User.email == email))
    if user is None:
        user = User(
            organization_id=organization.id,
            full_name=full_name,
            email=email,
            password_hash=hash_password(DEMO_PASSWORD),
            role=role,
            created_at=datetime.now(timezone.utc),
        )
        db.add(user)
        db.flush()
    return user


def seed_supplier(db: Session, operator: User, data: SupplierCreate, verifier: User | None = None) -> None:
    existing = select_in_organization(Supplier, operator.organization_id).where(
        Supplier.supplier_code == data.supplier_code
    )
    if db.scalar(existing) is not None:
        return
    supplier = create_supplier(db, operator, data)
    if verifier is not None:
        verification = BankAccountVerification(
            result="VERIFIED",
            verification_method="KNOWN_CONTACT_CHANNEL",
            note="Comprobación simulada para la demo.",
        )
        verify_account(db, verifier, supplier, supplier.bank_accounts[0].id, verification)


def seed_request(
    db: Session, operator: User, supplier_code: str, invoice_number: str, amount: str, iban: str, *, submit: bool = True
) -> PaymentRequest | None:
    """Return the request only if it has just been created."""
    supplier = db.scalar(
        select_in_organization(Supplier, operator.organization_id).where(Supplier.supplier_code == supplier_code)
    )
    existing = select_in_organization(PaymentRequest, operator.organization_id).where(
        PaymentRequest.supplier_id == supplier.id,
        PaymentRequest.invoice_number_normalized == normalize_invoice_number(invoice_number),
    )
    if db.scalar(existing) is not None:
        return None
    data = PaymentRequestCreate(
        supplier_id=supplier.id,
        invoice_number=invoice_number,
        amount=Decimal(amount),
        currency="EUR",
        invoice_date=date(2026, 12, 1),
        due_date=date(2026, 12, 31),
        beneficiary_iban=iban,
        description="Factura ficticia para la demo.",
    )
    request = create_request(db, operator, data)
    if submit:
        submit_request(db, operator, request.id)
    return request


def seed_demo() -> None:
    """Create synthetic data. The IBANs are fictitious: their check digits (00) are not valid."""
    db = SessionLocal()
    try:
        demo = get_or_create_organization(db, "PayShield Demo")
        get_or_create_user(db, demo, "Admin Demo", "admin@demo.local", "ADMIN")
        operator = get_or_create_user(db, demo, "Operador Demo", "operator@demo.local", "OPERATOR")
        approver = get_or_create_user(db, demo, "Aprobador Demo", "approver@demo.local", "APPROVER")
        # R04 needs two approvers other than the creator.
        get_or_create_user(db, demo, "Segundo Aprobador Demo", "approver2@demo.local", "APPROVER")
        get_or_create_user(db, demo, "Auditor Demo", "auditor@demo.local", "AUDITOR")

        # Second organization: shows that each company only sees its own data.
        other = get_or_create_organization(db, "Otra Empresa Demo")
        other_admin = get_or_create_user(db, other, "Admin Otra Empresa", "admin@otra.local", "ADMIN")
        db.commit()

        verified = SupplierCreate(
            supplier_code="SUP-001",
            legal_name="Suministros Ficticios S.L.",
            contact_email="contacto@suministros.invalid",
            bank_account=BankAccountCreate(
                account_holder="Suministros Ficticios S.L.", iban="ES0000000000000000001234"
            ),
        )
        unverified = SupplierCreate(
            supplier_code="SUP-002",
            legal_name="Transportes Inventados S.A.",
            contact_email="facturas@transportes.invalid",
            bank_account=BankAccountCreate(
                account_holder="Transportes Inventados S.A.", iban="ES0000000000000000005678"
            ),
        )
        foreign = SupplierCreate(
            supplier_code="SUP-001",
            legal_name="Proveedor de Otra Empresa S.L.",
            bank_account=BankAccountCreate(
                account_holder="Proveedor de Otra Empresa S.L.", iban="ES0000000000000000009999"
            ),
        )
        seed_supplier(db, operator, verified, verifier=approver)
        seed_supplier(db, operator, unverified)
        seed_supplier(db, other_admin, foreign)

        # One request per situation: draft, one approval, two approvals (R04), IBAN mismatch (R02), unverified (R01),
        # approved and rejected.
        seed_request(db, operator, "SUP-001", "DEMO-001", "320.00", "ES0000000000000000001234", submit=False)
        seed_request(db, operator, "SUP-001", "DEMO-002", "1250.00", "ES0000000000000000001234")
        seed_request(db, operator, "SUP-001", "DEMO-003", "8500.00", "ES0000000000000000001234")
        seed_request(db, operator, "SUP-001", "DEMO-004", "2400.00", "ES0000000000000000006666")
        seed_request(db, operator, "SUP-002", "DEMO-005", "780.00", "ES0000000000000000005678")
        approved = seed_request(db, operator, "SUP-001", "DEMO-006", "450.00", "ES0000000000000000001234")
        if approved is not None:
            approve_request(db, approver, approved.id, "Factura comprobada con el pedido.")
        rejected = seed_request(db, operator, "SUP-001", "DEMO-007", "990.00", "ES0000000000000000001234")
        if rejected is not None:
            reject_request(db, approver, rejected.id, "El servicio facturado no se ha recibido.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_demo()
