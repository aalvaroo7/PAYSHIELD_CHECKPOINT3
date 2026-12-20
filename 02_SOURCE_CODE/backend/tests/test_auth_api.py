from app.core.config import FRONTEND_ORIGIN
from app.core.security import hash_password

ME = "/api/v1/auth/me"


def test_login_and_generic_failure(client, db, make_actor) -> None:
    user = make_actor("ADMIN").user
    user.password_hash = hash_password("DemoPassword-OnlyForLocal")
    db.commit()

    login = {"email": user.email, "password": "DemoPassword-OnlyForLocal"}
    response = client.post("/api/v1/auth/login", json=login)
    assert response.status_code == 200
    assert response.json()["role"] == "ADMIN"

    wrong_password = client.post("/api/v1/auth/login", json=login | {"password": "wrong-password"})
    unknown_email = client.post("/api/v1/auth/login", json=login | {"email": "nobody@a.local"})
    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()


def test_session_lives_in_a_protected_cookie_until_logout(client, db, make_actor) -> None:
    user = make_actor("ADMIN").user
    user.password_hash = hash_password("DemoPassword-OnlyForLocal")
    db.commit()
    assert client.get(ME).status_code == 401

    response = client.post("/api/v1/auth/login", json={"email": user.email, "password": "DemoPassword-OnlyForLocal"})
    cookie = response.headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=strict" in cookie
    # The token is never handed to the scripts of the page.
    assert response.cookies["payshield_session"] not in response.text
    assert client.get(ME).json()["email"] == user.email

    assert client.post("/api/v1/auth/logout").status_code == 204
    assert client.get(ME).status_code == 401


def test_invalid_token_is_rejected(client) -> None:
    for token in ("", "not-a-token", "a.b.c"):
        assert client.get(ME, headers={"Cookie": f"payshield_session={token}"}).status_code == 401


def test_changes_from_foreign_pages_are_rejected(client, make_actor) -> None:
    headers = make_actor("ADMIN").headers
    url, body = "/api/v1/organization", {"approval_threshold_eur": "100"}
    foreign = client.patch(url, json=body, headers=headers | {"Origin": "https://evil.example"})
    assert (foreign.status_code, foreign.json()["error"]["code"]) == (403, "FOREIGN_ORIGIN")
    for origin in (FRONTEND_ORIGIN, "http://testserver"):
        assert client.patch(url, json=body, headers=headers | {"Origin": origin}).status_code == 200
