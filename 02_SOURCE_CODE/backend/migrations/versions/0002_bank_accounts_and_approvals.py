"""Adopt the data model of the Physical Architecture: account history, assessments and decisions."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0002_accounts_and_approvals"
down_revision = "0001_initial_schema"
branch_labels = None
depends_on = None

UUID = postgresql.UUID(as_uuid=True)
TIMESTAMP = sa.DateTime(timezone=True)


def upgrade() -> None:
    # No released version could create payment requests. Stop rather than delete unexpected data.
    if op.get_bind().scalar(sa.text("SELECT count(*) FROM payment_requests")):
        raise RuntimeError("payment_requests contains data; migrate it manually before upgrading.")

    op.add_column("organizations",
        sa.Column("approval_threshold_eur", sa.Numeric(12, 2), nullable=False, server_default=sa.text("5000.00")))
    op.create_check_constraint("ck_organizations_threshold_positive", "organizations", "approval_threshold_eur > 0")

    op.rename_table("audit_logs", "audit_events")
    op.alter_column("audit_events", "action", new_column_name="event_type")
    op.create_index("ix_audit_events_org_created", "audit_events", ["organization_id", "created_at"])

    op.add_column("suppliers", sa.Column("tax_id", sa.String(40)))
    op.add_column("suppliers", sa.Column("contact_phone", sa.String(40)))
    op.create_table("supplier_bank_accounts",
        sa.Column("id", UUID, primary_key=True),
        sa.Column("supplier_id", UUID, sa.ForeignKey("suppliers.id"), nullable=False),
        sa.Column("account_holder", sa.String(180), nullable=False),
        sa.Column("iban", sa.String(34), nullable=False),
        sa.Column("status", sa.String(30), nullable=False),
        sa.Column("requested_by", UUID, sa.ForeignKey("users.id")),
        sa.Column("requested_at", TIMESTAMP, nullable=False),
        sa.Column("verified_by", UUID, sa.ForeignKey("users.id")),
        sa.Column("verified_at", TIMESTAMP),
        sa.Column("verification_method", sa.String(40)),
        sa.Column("verification_note", sa.Text()),
        sa.CheckConstraint("status IN ('PENDING_VERIFICATION', 'VERIFIED', 'REJECTED', 'SUPERSEDED')",
            name="ck_supplier_bank_accounts_status"))
    op.create_index("ix_supplier_bank_accounts_supplier", "supplier_bank_accounts", ["supplier_id"])
    op.create_index("uq_supplier_bank_accounts_one_verified", "supplier_bank_accounts", ["supplier_id"],
        unique=True, postgresql_where=sa.text("status = 'VERIFIED'"))
    op.create_index("uq_supplier_bank_accounts_one_pending", "supplier_bank_accounts", ["supplier_id"],
        unique=True, postgresql_where=sa.text("status = 'PENDING_VERIFICATION'"))
    # The first schema kept who registered the account only in the audit trail.
    op.execute("""
        INSERT INTO supplier_bank_accounts (id, supplier_id, account_holder, iban, status, requested_by, requested_at,
                                            verified_by, verified_at, verification_method, verification_note)
        SELECT gen_random_uuid(), s.id, s.bank_account_holder, s.bank_iban,
               CASE WHEN s.bank_verified_at IS NULL THEN 'PENDING_VERIFICATION' ELSE 'VERIFIED' END,
               e.actor_user_id, COALESCE(e.created_at, s.created_at), s.bank_verified_by, s.bank_verified_at,
               CASE WHEN s.bank_verified_at IS NULL THEN NULL ELSE 'KNOWN_CONTACT_CHANNEL' END,
               s.bank_verification_note
        FROM suppliers s
        LEFT JOIN LATERAL (
            SELECT actor_user_id, created_at FROM audit_events
            WHERE entity_type = 'supplier' AND entity_id = s.id
              AND event_type IN ('SUPPLIER_CREATED', 'SUPPLIER_BANK_ACCOUNT_CHANGED')
            ORDER BY created_at DESC LIMIT 1
        ) e ON true
    """)
    for column in ("bank_account_holder", "bank_iban", "bank_verified_at", "bank_verified_by", "bank_verification_note"):
        op.drop_column("suppliers", column)

    op.drop_table("payment_requests")
    op.create_table("payment_requests",
        sa.Column("id", UUID, primary_key=True),
        sa.Column("organization_id", UUID, sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("supplier_id", UUID, sa.ForeignKey("suppliers.id"), nullable=False),
        sa.Column("created_by", UUID, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("invoice_number", sa.String(80), nullable=False),
        sa.Column("invoice_number_normalized", sa.String(80), nullable=False),
        sa.Column("amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("currency", sa.String(3), nullable=False),
        sa.Column("invoice_date", sa.Date(), nullable=False),
        sa.Column("due_date", sa.Date()),
        sa.Column("beneficiary_iban", sa.String(34), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("status", sa.String(30), nullable=False),
        sa.Column("submitted_at", TIMESTAMP),
        sa.Column("created_at", TIMESTAMP, nullable=False),
        sa.Column("updated_at", TIMESTAMP, nullable=False),
        sa.CheckConstraint("amount > 0", name="ck_payment_requests_amount_positive"),
        sa.CheckConstraint("currency = 'EUR'", name="ck_payment_requests_currency_eur"),
        sa.CheckConstraint("status IN ('DRAFT', 'BLOCKED', 'PENDING_APPROVAL', 'PENDING_SECOND_APPROVAL', "
            "'APPROVED', 'REJECTED')", name="ck_payment_requests_status"),
        sa.UniqueConstraint("organization_id", "supplier_id", "invoice_number_normalized",
            name="uq_payment_requests_invoice"))
    op.create_index("ix_payment_requests_org_status", "payment_requests", ["organization_id", "status"])
    op.create_index("ix_payment_requests_org_created", "payment_requests", ["organization_id", "created_at"])

    op.create_table("risk_assessments",
        sa.Column("id", UUID, primary_key=True),
        sa.Column("payment_request_id", UUID, sa.ForeignKey("payment_requests.id"), nullable=False),
        sa.Column("risk_level", sa.String(10), nullable=False),
        sa.Column("decision", sa.String(30), nullable=False),
        sa.Column("findings", postgresql.JSONB(), nullable=False),
        sa.Column("required_approvals", sa.SmallInteger(), nullable=False),
        sa.Column("engine_version", sa.String(20), nullable=False),
        sa.Column("created_at", TIMESTAMP, nullable=False),
        sa.CheckConstraint("risk_level IN ('LOW', 'HIGH')", name="ck_risk_assessments_level"),
        sa.CheckConstraint("decision IN ('ALLOW_TO_APPROVAL', 'BLOCK')", name="ck_risk_assessments_decision"),
        sa.CheckConstraint("required_approvals IN (1, 2)", name="ck_risk_assessments_required_approvals"))
    op.create_index("ix_risk_assessments_request", "risk_assessments", ["payment_request_id"])

    op.create_table("approval_decisions",
        sa.Column("id", UUID, primary_key=True),
        sa.Column("payment_request_id", UUID, sa.ForeignKey("payment_requests.id"), nullable=False),
        sa.Column("approver_id", UUID, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("decision", sa.String(20), nullable=False),
        sa.Column("reason", sa.Text()),
        sa.Column("decided_at", TIMESTAMP, nullable=False),
        sa.CheckConstraint("decision IN ('APPROVED', 'REJECTED')", name="ck_approval_decisions_decision"),
        sa.CheckConstraint("decision <> 'REJECTED' OR reason IS NOT NULL", name="ck_approval_decisions_reason"),
        sa.UniqueConstraint("payment_request_id", "approver_id", name="uq_approval_decisions_approver"))


def downgrade() -> None:
    raise NotImplementedError("Going back would lose the bank account history. Restore a backup instead.")
