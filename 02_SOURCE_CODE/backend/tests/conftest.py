"""Integration tests run against a real PostgreSQL, in a separate database that is recreated on every run."""

import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest
from sqlalchemy import create_engine, make_url, text

DEFAULT_URL = "postgresql+psycopg://payshield:payshield_local_only@localhost:5432/payshield"
SERVER_URL = make_url(os.environ.get("DATABASE_URL", DEFAULT_URL))
TEST_DATABASE = "payshield_test"
# Must be set before importing the app, which creates its engine at import time.
os.environ["DATABASE_URL"] = SERVER_URL.set(database=TEST_DATABASE).render_as_string(hide_password=False)

from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.api.dependencies import SESSION_COOKIE  # noqa: E402
from app.core.security import create_access_token  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.db.session import SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models.entities import Organization, User  # noqa: E402
from tests.helpers import create_supplier, verify_pending_account  # noqa: E402

BACKEND_DIR = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def migrated_database():
    server = create_engine(SERVER_URL, isolation_level="AUTOCOMMIT")
    with server.connect() as connection:
        connection.execute(text(f"DROP DATABASE IF EXISTS {TEST_DATABASE} WITH (FORCE)"))
        connection.execute(text(f"CREATE DATABASE {TEST_DATABASE}"))
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND_DIR / "migrations"))
    command.upgrade(config, "head")
    yield
    engine.dispose()
    server.dispose()


@pytest.fixture
def db(migrated_database):
    with engine.begin() as connection:
        tables = ", ".join(table.name for table in Base.metadata.sorted_tables)
        connection.execute(text(f"TRUNCATE {tables}"))
    with SessionLocal() as session:
        yield session


@pytest.fixture
def client(db):
    return TestClient(app)


@dataclass
class Actor:
    user: User
    headers: dict[str, str]


@pytest.fixture
def make_actor(db):
    """Create a user in the named organization (created on first use) with a valid token."""
    organizations: dict[str, Organization] = {}

    def _make_actor(role: str, organization: str = "A", name: str = "user") -> Actor:
        now = datetime.now(timezone.utc)
        if organization not in organizations:
            organizations[organization] = Organization(name=organization, created_at=now)
            db.add(organizations[organization])
            db.flush()
        user = User(
            organization_id=organizations[organization].id,
            full_name=name,
            email=f"{name}-{role}@{organization}.local".lower(),
            password_hash="not-used",
            role=role,
            created_at=now,
        )
        db.add(user)
        db.commit()
        return Actor(user=user, headers={"Cookie": f"{SESSION_COOKIE}={create_access_token(user.id)}"})

    return _make_actor


@pytest.fixture
def company(client, make_actor):
    """Organization A with its people and one supplier whose account is verified."""
    operator, approver = make_actor("OPERATOR"), make_actor("APPROVER")
    supplier_id = create_supplier(client, operator)
    verify_pending_account(client, approver, supplier_id)
    return SimpleNamespace(operator=operator, approver=approver, supplier_id=supplier_id)
