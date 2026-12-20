import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.core.crypto import fingerprint
from app.db.base import Base
from app.db.types import EncryptedString

PENDING_VERIFICATION = "PENDING_VERIFICATION"
VERIFIED = "VERIFIED"
REJECTED = "REJECTED"
SUPERSEDED = "SUPERSEDED"

DRAFT = "DRAFT"
BLOCKED = "BLOCKED"
PENDING_APPROVAL = "PENDING_APPROVAL"
PENDING_SECOND_APPROVAL = "PENDING_SECOND_APPROVAL"
APPROVED = "APPROVED"


class Organization(Base):
    __tablename__ = "organizations"
    __table_args__ = (CheckConstraint("approval_threshold_eur > 0", name="ck_organizations_threshold_positive"),)
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    approval_threshold_eur: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False, default=Decimal("5000.00"), server_default=text("5000.00")
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class User(Base):
    __tablename__ = "users"
    __table_args__ = (UniqueConstraint("email", name="uq_users_email"),)
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"), nullable=False)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class Supplier(Base):
    __tablename__ = "suppliers"
    __table_args__ = (UniqueConstraint("organization_id", "supplier_code"),)
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"), nullable=False)
    supplier_code: Mapped[str] = mapped_column(String(40), nullable=False)
    legal_name: Mapped[str] = mapped_column(String(180), nullable=False)
    tax_id: Mapped[str | None] = mapped_column(String(40))
    contact_email: Mapped[str | None] = mapped_column(String(255))
    contact_phone: Mapped[str | None] = mapped_column(String(40))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    bank_accounts: Mapped[list["SupplierBankAccount"]] = relationship(
        lazy="selectin", order_by="SupplierBankAccount.requested_at.desc()"
    )

    def account_with_status(self, status: str) -> "SupplierBankAccount | None":
        return next((account for account in self.bank_accounts if account.status == status), None)


class SupplierBankAccount(Base):
    """Every account a supplier has had. The VERIFIED one is the reference for payment requests."""

    __tablename__ = "supplier_bank_accounts"
    __table_args__ = (
        CheckConstraint(
            "status IN ('PENDING_VERIFICATION', 'VERIFIED', 'REJECTED', 'SUPERSEDED')",
            name="ck_supplier_bank_accounts_status",
        ),
        Index("ix_supplier_bank_accounts_supplier", "supplier_id"),
        Index(
            "uq_supplier_bank_accounts_one_verified",
            "supplier_id",
            unique=True,
            postgresql_where=text("status = 'VERIFIED'"),
        ),
        Index(
            "uq_supplier_bank_accounts_one_pending",
            "supplier_id",
            unique=True,
            postgresql_where=text("status = 'PENDING_VERIFICATION'"),
        ),
    )
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    supplier_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("suppliers.id"), nullable=False)
    account_holder: Mapped[str] = mapped_column(String(180), nullable=False)
    iban: Mapped[str] = mapped_column(EncryptedString(120), nullable=False)
    iban_fingerprint: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False)
    # Only NULL for accounts migrated from the first schema without an audit trail.
    requested_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    requested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    verified_by: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    verification_method: Mapped[str | None] = mapped_column(String(40))
    verification_note: Mapped[str | None] = mapped_column(Text)

    @validates("iban")
    def _update_fingerprint(self, _key: str, iban: str) -> str:
        self.iban_fingerprint = fingerprint(iban)
        return iban


class PaymentRequest(Base):
    __tablename__ = "payment_requests"
    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_payment_requests_amount_positive"),
        CheckConstraint("currency = 'EUR'", name="ck_payment_requests_currency_eur"),
        CheckConstraint(
            "status IN ('DRAFT', 'BLOCKED', 'PENDING_APPROVAL', 'PENDING_SECOND_APPROVAL', 'APPROVED', 'REJECTED')",
            name="ck_payment_requests_status",
        ),
        # R03. A rejected request does not prevent presenting the corrected invoice again.
        Index(
            "uq_payment_requests_live_invoice",
            "organization_id",
            "supplier_id",
            "invoice_number_normalized",
            unique=True,
            postgresql_where=text("status <> 'REJECTED'"),
        ),
        Index("ix_payment_requests_org_status", "organization_id", "status"),
        Index("ix_payment_requests_org_created", "organization_id", "created_at"),
    )
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"), nullable=False)
    supplier_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("suppliers.id"), nullable=False)
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    invoice_number: Mapped[str] = mapped_column(String(80), nullable=False)
    invoice_number_normalized: Mapped[str] = mapped_column(String(80), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    invoice_date: Mapped[date] = mapped_column(Date, nullable=False)
    due_date: Mapped[date | None] = mapped_column(Date)
    beneficiary_iban: Mapped[str] = mapped_column(EncryptedString(120), nullable=False)
    beneficiary_iban_fingerprint: Mapped[str] = mapped_column(String(64), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(30), nullable=False)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    supplier: Mapped[Supplier] = relationship(lazy="selectin")
    creator: Mapped[User] = relationship(lazy="selectin")
    assessments: Mapped[list["RiskAssessment"]] = relationship(
        lazy="selectin", order_by="RiskAssessment.created_at.desc()"
    )
    decisions: Mapped[list["ApprovalDecision"]] = relationship(
        lazy="selectin", order_by="ApprovalDecision.decided_at"
    )

    @validates("beneficiary_iban")
    def _update_fingerprint(self, _key: str, iban: str) -> str:
        self.beneficiary_iban_fingerprint = fingerprint(iban)
        return iban


class RiskAssessment(Base):
    """Result of one evaluation. A reassessment adds a row instead of replacing the previous one."""

    __tablename__ = "risk_assessments"
    __table_args__ = (
        CheckConstraint("risk_level IN ('LOW', 'HIGH')", name="ck_risk_assessments_level"),
        CheckConstraint("decision IN ('ALLOW_TO_APPROVAL', 'BLOCK')", name="ck_risk_assessments_decision"),
        CheckConstraint("required_approvals IN (1, 2)", name="ck_risk_assessments_required_approvals"),
        Index("ix_risk_assessments_request", "payment_request_id"),
    )
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    payment_request_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("payment_requests.id"), nullable=False)
    risk_level: Mapped[str] = mapped_column(String(10), nullable=False)
    decision: Mapped[str] = mapped_column(String(30), nullable=False)
    findings: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    required_approvals: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    engine_version: Mapped[str] = mapped_column(String(20), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class ApprovalDecision(Base):
    __tablename__ = "approval_decisions"
    __table_args__ = (
        CheckConstraint("decision IN ('APPROVED', 'REJECTED')", name="ck_approval_decisions_decision"),
        CheckConstraint("decision <> 'REJECTED' OR reason IS NOT NULL", name="ck_approval_decisions_reason"),
        UniqueConstraint("payment_request_id", "approver_id", name="uq_approval_decisions_approver"),
    )
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    payment_request_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("payment_requests.id"), nullable=False)
    approver_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    decision: Mapped[str] = mapped_column(String(20), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text)
    decided_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    approver: Mapped[User] = relationship(lazy="selectin")


class AuditEvent(Base):
    __tablename__ = "audit_events"
    __table_args__ = (Index("ix_audit_events_org_created", "organization_id", "created_at"),)
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"), nullable=False)
    actor_user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id"))
    event_type: Mapped[str] = mapped_column(String(60), nullable=False)
    entity_type: Mapped[str] = mapped_column(String(60), nullable=False)
    entity_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    metadata_json: Mapped[dict] = mapped_column("metadata", JSONB, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    actor: Mapped[User | None] = relationship(lazy="selectin")
