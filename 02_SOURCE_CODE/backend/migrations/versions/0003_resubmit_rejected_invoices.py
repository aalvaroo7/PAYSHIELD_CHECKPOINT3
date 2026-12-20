"""Allow an invoice to be presented again once its previous request has been rejected."""
from alembic import op
import sqlalchemy as sa

revision = "0003_resubmit_rejected"
down_revision = "0002_accounts_and_approvals"
branch_labels = None
depends_on = None

COLUMNS = ["organization_id", "supplier_id", "invoice_number_normalized"]


def upgrade() -> None:
    op.drop_constraint("uq_payment_requests_invoice", "payment_requests", type_="unique")
    op.create_index("uq_payment_requests_live_invoice", "payment_requests", COLUMNS,
        unique=True, postgresql_where=sa.text("status <> 'REJECTED'"))


def downgrade() -> None:
    op.drop_index("uq_payment_requests_live_invoice", table_name="payment_requests")
    op.create_unique_constraint("uq_payment_requests_invoice", "payment_requests", COLUMNS)
