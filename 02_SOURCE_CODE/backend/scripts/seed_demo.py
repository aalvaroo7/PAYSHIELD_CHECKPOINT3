from datetime import datetime, timezone

from sqlalchemy import select

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.entities import Organization, User


def seed_demo() -> None:
    db = SessionLocal()
    try:
        organization = db.scalar(select(Organization).where(Organization.name == "PayShield Demo"))
        if organization is None:
            organization = Organization(name="PayShield Demo", created_at=datetime.now(timezone.utc))
            db.add(organization)
            db.flush()
        users = [
            ("Admin Demo", "admin@demo.local", "ADMIN"),
            ("Operador Demo", "operator@demo.local", "OPERATOR"),
            ("Aprobador Demo", "approver@demo.local", "APPROVER"),
            ("Auditor Demo", "auditor@demo.local", "AUDITOR"),
        ]
        for full_name, email, role in users:
            if db.scalar(select(User).where(User.email == email)) is None:
                db.add(User(organization_id=organization.id, full_name=full_name, email=email, password_hash=hash_password("DemoPassword-OnlyForLocal"), role=role, created_at=datetime.now(timezone.utc)))
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed_demo()

