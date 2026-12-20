"""Make user emails unique across organizations: the login form does not ask for the organization."""
from alembic import op

revision = "0004_unique_user_email"
down_revision = "0003_resubmit_rejected"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Login compares in lower case. If two accounts share an email this fails and nothing is changed.
    op.execute("UPDATE users SET email = lower(email) WHERE email <> lower(email)")
    op.drop_constraint("users_organization_id_email_key", "users", type_="unique")
    op.create_unique_constraint("uq_users_email", "users", ["email"])


def downgrade() -> None:
    op.drop_constraint("uq_users_email", "users", type_="unique")
    op.create_unique_constraint("users_organization_id_email_key", "users", ["organization_id", "email"])
