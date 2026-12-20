import importlib.util
import re
from concurrent.futures import ThreadPoolExecutor

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import text

from app.core.crypto import decrypt, encrypt, fingerprint, load_key
from app.db.session import engine
from tests.conftest import BACKEND_DIR
from tests.helpers import submit

IBAN = "ES0011112222333344441234"
COLUMNS = "SELECT iban, iban_fingerprint FROM supplier_bank_accounts"


def test_encryption_is_reversible_and_never_repeats() -> None:
    first, second = encrypt(IBAN), encrypt(IBAN)
    assert first != second
    assert IBAN not in first
    assert decrypt(first) == decrypt(second) == IBAN


def test_altered_or_plain_values_are_not_accepted() -> None:
    stored = encrypt(IBAN)
    altered = stored[:20] + ("A" if stored[20] != "A" else "B") + stored[21:]
    for value in (altered, IBAN, "v1:", "v1:***"):
        with pytest.raises(ValueError):
            decrypt(value)


def test_fingerprint_identifies_the_value_without_revealing_it() -> None:
    assert fingerprint(IBAN) == fingerprint(IBAN) != fingerprint(IBAN[:-1] + "5")
    assert re.fullmatch("[0-9a-f]{64}", fingerprint(IBAN))


def test_keys_are_required_valid_and_created_only_once(monkeypatch, tmp_path) -> None:
    monkeypatch.delenv("KEYS_DIR", raising=False)
    with pytest.raises(RuntimeError, match="Define TEST_KEY"):
        load_key("TEST_KEY")
    monkeypatch.setenv("TEST_KEY", "corta")
    with pytest.raises(RuntimeError, match="64 caracteres"):
        load_key("TEST_KEY")

    monkeypatch.delenv("TEST_KEY")
    monkeypatch.setenv("KEYS_DIR", str(tmp_path))
    with ThreadPoolExecutor(8) as pool:
        assert len(set(pool.map(load_key, ["TEST_KEY"] * 8))) == 1
    assert [path.name for path in tmp_path.iterdir()] == ["test_key"]
    assert (tmp_path / "test_key").stat().st_mode & 0o077 == 0


def test_database_never_stores_a_readable_iban(client, db, company) -> None:
    submit(client, company.operator, company.supplier_id)
    for table in ("supplier_bank_accounts", "payment_requests", "audit_events"):
        rows = db.execute(text(f"SELECT row_to_json(t)::text FROM {table} t")).scalars().all()
        assert rows
        assert not re.search(r"ES\d{6,}", "".join(rows))


def test_migration_encrypts_existing_accounts_and_can_be_undone(client, db, company) -> None:
    path = BACKEND_DIR / "migrations/versions/0005_encrypt_ibans.py"
    spec = importlib.util.spec_from_file_location("migration_0005", path)
    migration = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(migration)
    db.rollback()

    with engine.connect() as connection:
        # Everything is rolled back at the end: the other tests keep the current schema.
        with Operations.context(MigrationContext.configure(connection)):
            migration.downgrade()
            assert connection.execute(text("SELECT iban FROM supplier_bank_accounts")).scalar_one() == IBAN
            migration.upgrade()
            stored = connection.execute(text(COLUMNS)).one()
        assert decrypt(stored.iban) == IBAN
        assert stored.iban_fingerprint == fingerprint(IBAN)
        connection.rollback()
