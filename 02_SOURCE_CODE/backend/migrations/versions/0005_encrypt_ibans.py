"""Encrypt the stored IBANs and add their fingerprints."""
import sqlalchemy as sa
from alembic import op

from app.core.crypto import decrypt, encrypt, fingerprint

revision = "0005_encrypt_ibans"
down_revision = "0004_unique_user_email"
branch_labels = None
depends_on = None

COLUMNS = (("supplier_bank_accounts", "iban"), ("payment_requests", "beneficiary_iban"))


def upgrade() -> None:
    connection = op.get_bind()
    for table, column in COLUMNS:
        op.alter_column(table, column, type_=sa.String(120), existing_type=sa.String(34), existing_nullable=False)
        op.add_column(table, sa.Column(f"{column}_fingerprint", sa.String(64)))
        for row in connection.execute(sa.text(f"SELECT id, {column} AS iban FROM {table}")).all():
            connection.execute(
                sa.text(f"UPDATE {table} SET {column} = :iban, {column}_fingerprint = :fingerprint WHERE id = :id"),
                {"id": row.id, "iban": encrypt(row.iban), "fingerprint": fingerprint(row.iban)},
            )
        op.alter_column(table, f"{column}_fingerprint", existing_type=sa.String(64), nullable=False)


def downgrade() -> None:
    connection = op.get_bind()
    for table, column in COLUMNS:
        for row in connection.execute(sa.text(f"SELECT id, {column} AS iban FROM {table}")).all():
            connection.execute(
                sa.text(f"UPDATE {table} SET {column} = :iban WHERE id = :id"),
                {"id": row.id, "iban": decrypt(row.iban)},
            )
        op.drop_column(table, f"{column}_fingerprint")
        op.alter_column(table, column, type_=sa.String(34), existing_type=sa.String(120), existing_nullable=False)
