from uuid import uuid4

from app.schemas.auth import AuthenticatedUser, LoginRequest


def test_synthetic_demo_email_is_accepted() -> None:
    login = LoginRequest(email="operator@demo.local", password="DemoPassword-OnlyForLocal")
    assert login.email == "operator@demo.local"
    user = AuthenticatedUser(
        id=uuid4(), organization_id=uuid4(), full_name="Operador Demo",
        email=login.email, role="OPERATOR",
    )
    assert user.email == login.email
