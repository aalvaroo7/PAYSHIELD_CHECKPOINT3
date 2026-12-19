from uuid import uuid4

import pytest
from sqlalchemy import select

from app.core.security import hash_password
from app.models.entities import AuditLog

URL = "/api/v1/suppliers"
IBAN = "ES0011112222333344441234"
OTHER_IBAN = "ES0011112222333344445678"
VERIFICATION = {"verification_method": "KNOWN_CONTACT_CHANNEL", "note": "Llamada al contacto conocido."}


def supplier_payload(**overrides) -> dict:
    return {
        "supplier_code": "SUP-001",
        "legal_name": "Proveedor Demo S.L.",
        "contact_email": "contacto@example.invalid",
        "bank_account_holder": "Proveedor Demo S.L.",
        "bank_iban": IBAN,
    } | overrides


def create(client, actor, **overrides) -> dict:
    response = client.post(URL, json=supplier_payload(**overrides), headers=actor.headers)
    assert response.status_code == 201, response.text
    return response.json()


def audit_events(db, supplier_id: str) -> list[AuditLog]:
    return list(db.scalars(select(AuditLog).where(AuditLog.entity_id == supplier_id).order_by(AuditLog.created_at)))


# --- Login ---


def test_login_and_generic_failure(client, db, make_actor) -> None:
    user = make_actor("ADMIN").user
    user.password_hash = hash_password("DemoPassword-OnlyForLocal")
    db.commit()

    login = {"email": user.email, "password": "DemoPassword-OnlyForLocal"}
    response = client.post("/api/v1/auth/login", json=login)
    assert response.status_code == 200
    assert response.json()["user"]["role"] == "ADMIN"

    wrong_password = client.post("/api/v1/auth/login", json=login | {"password": "wrong-password"})
    unknown_email = client.post("/api/v1/auth/login", json=login | {"email": "nobody@a.local"})
    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()


# --- Create and read ---


def test_create_normalizes_and_masks_iban(client, db, make_actor) -> None:
    admin = make_actor("ADMIN")
    supplier = create(client, admin, bank_iban="es00 1111 2222 3333 4444 1234")
    assert supplier["bank_iban_masked"] == "ES** **** **** **** **** 1234"
    assert supplier["bank_verified"] is False

    for url in (URL, f"{URL}/{supplier['id']}"):
        response = client.get(url, headers=admin.headers)
        assert response.status_code == 200
        assert IBAN not in response.text

    (event,) = audit_events(db, supplier["id"])
    assert (event.action, event.actor_user_id) == ("SUPPLIER_CREATED", admin.user.id)
    assert IBAN not in str(event.metadata_json)


def test_duplicate_code_conflicts_only_inside_the_organization(client, make_actor) -> None:
    admin = make_actor("ADMIN")
    create(client, admin)
    response = client.post(URL, json=supplier_payload(), headers=admin.headers)
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "SUPPLIER_CODE_EXISTS"
    create(client, make_actor("ADMIN", organization="B"))


@pytest.mark.parametrize(
    "overrides",
    [
        {"bank_iban": "ES00SECRET"},
        {"legal_name": "   "},
        {"contact_email": "no-es-un-email"},
        {"organization_id": str(uuid4())},
        {"bank_verified": True},
    ],
)
def test_create_rejects_invalid_data_without_echoing_it(client, make_actor, overrides) -> None:
    response = client.post(URL, json=supplier_payload(**overrides), headers=make_actor("ADMIN").headers)
    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "VALIDATION_ERROR"
    assert list(error["details"]["fields"]) == list(overrides)
    assert "SECRET" not in response.text


def test_search_and_pagination(client, make_actor) -> None:
    admin = make_actor("ADMIN")
    for code, name in [("A-1", "Alfa"), ("B-1", "Beta"), ("C-1", "100% Gamma")]:
        create(client, admin, supplier_code=code, legal_name=name)

    def names(**params) -> tuple[list[str], int]:
        body = client.get(URL, params=params, headers=admin.headers).json()
        return [item["legal_name"] for item in body["items"]], body["total"]

    assert names(search="bet") == (["Beta"], 1)
    assert names(search="a-1") == (["Alfa"], 1)
    assert names(search="%") == (["100% Gamma"], 1)
    page, total = names(limit=1, offset=1)
    assert (len(page), total) == (1, 3)


# --- Roles ---


def test_every_role_reads_but_only_admin_writes(client, make_actor) -> None:
    supplier = create(client, make_actor("ADMIN"))
    detail = f"{URL}/{supplier['id']}"
    for role in ("OPERATOR", "APPROVER", "AUDITOR"):
        headers = make_actor(role).headers
        assert client.get(URL, headers=headers).status_code == 200
        assert client.get(detail, headers=headers).status_code == 200
        assert client.post(URL, json=supplier_payload(supplier_code="X"), headers=headers).status_code == 403
        assert client.patch(detail, json={"legal_name": "X"}, headers=headers).status_code == 403


def test_operator_and_auditor_cannot_verify(client, make_actor) -> None:
    supplier = create(client, make_actor("ADMIN"))
    for role in ("OPERATOR", "AUDITOR"):
        response = client.post(
            f"{URL}/{supplier['id']}/verify-bank-account", json=VERIFICATION, headers=make_actor(role).headers
        )
        assert response.status_code == 403


def test_anonymous_requests_are_rejected(client) -> None:
    response = client.get(URL)
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHORIZED"


# --- Update and verification ---


def test_update_is_audited_and_keeps_verification(client, db, make_actor) -> None:
    admin, approver = make_actor("ADMIN"), make_actor("APPROVER")
    detail = f"{URL}/{create(client, admin)['id']}"
    client.post(f"{detail}/verify-bank-account", json=VERIFICATION, headers=approver.headers)

    # Re-sending the same IBAN is not a change of account.
    changes = {"legal_name": "Nuevo nombre", "contact_email": None, "bank_iban": IBAN}
    body = client.patch(detail, json=changes, headers=admin.headers).json()
    assert (body["legal_name"], body["contact_email"], body["bank_verified"]) == ("Nuevo nombre", None, True)

    event = audit_events(db, body["id"])[-1]
    assert event.action == "SUPPLIER_UPDATED"
    assert event.metadata_json == {"changed_fields": ["contact_email", "legal_name"]}


def test_update_without_changes_is_not_audited(client, db, make_actor) -> None:
    admin = make_actor("ADMIN")
    supplier = create(client, admin)
    response = client.patch(f"{URL}/{supplier['id']}", json={"bank_iban": IBAN}, headers=admin.headers)
    assert response.status_code == 200
    assert len(audit_events(db, supplier["id"])) == 1


def test_update_rejects_null_in_required_fields(client, make_actor) -> None:
    admin = make_actor("ADMIN")
    detail = f"{URL}/{create(client, admin)['id']}"
    assert client.patch(detail, json={"bank_iban": None}, headers=admin.headers).status_code == 422


@pytest.mark.parametrize("change", [{"bank_iban": OTHER_IBAN}, {"bank_account_holder": "Otro titular"}])
def test_bank_account_change_resets_verification(client, db, make_actor, change) -> None:
    admin, approver = make_actor("ADMIN"), make_actor("APPROVER")
    detail = f"{URL}/{create(client, admin)['id']}"
    verified = client.post(f"{detail}/verify-bank-account", json=VERIFICATION, headers=approver.headers)
    assert verified.json()["bank_verified"] is True

    body = client.patch(detail, json=change, headers=admin.headers).json()
    assert body["bank_verified"] is False

    event = audit_events(db, body["id"])[-1]
    assert event.action == "SUPPLIER_BANK_ACCOUNT_CHANGED"
    assert event.metadata_json["previously_verified"] is True
    assert IBAN not in str(event.metadata_json) and OTHER_IBAN not in str(event.metadata_json)


def test_verification_records_who_and_cannot_be_repeated(client, db, make_actor) -> None:
    supplier = create(client, make_actor("ADMIN"))
    approver = make_actor("APPROVER")
    url = f"{URL}/{supplier['id']}/verify-bank-account"
    assert client.post(url, json=VERIFICATION | {"note": " "}, headers=approver.headers).status_code == 422

    response = client.post(url, json=VERIFICATION, headers=approver.headers)
    assert response.status_code == 200
    assert response.json()["bank_verified"] is True
    event = audit_events(db, supplier["id"])[-1]
    assert (event.action, event.actor_user_id) == ("SUPPLIER_BANK_ACCOUNT_VERIFIED", approver.user.id)

    repeated = client.post(url, json=VERIFICATION, headers=approver.headers)
    assert repeated.status_code == 409


def test_last_editor_of_the_account_cannot_verify_it(client, make_actor) -> None:
    creator, editor = make_actor("ADMIN", name="creator"), make_actor("ADMIN", name="editor")
    detail = f"{URL}/{create(client, creator)['id']}"
    url = f"{detail}/verify-bank-account"

    response = client.post(url, json=VERIFICATION, headers=creator.headers)
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "SELF_VERIFICATION_NOT_ALLOWED"

    client.patch(detail, json={"bank_iban": OTHER_IBAN}, headers=editor.headers)
    assert client.post(url, json=VERIFICATION, headers=editor.headers).status_code == 403
    assert client.post(url, json=VERIFICATION, headers=creator.headers).status_code == 200


# --- Organization isolation (T-007) ---


def test_other_organization_cannot_see_or_modify_a_supplier(client, db, make_actor) -> None:
    supplier = create(client, make_actor("ADMIN", organization="A"))
    intruder = make_actor("ADMIN", organization="B")
    detail = f"{URL}/{supplier['id']}"

    assert client.get(URL, headers=intruder.headers).json() == {"items": [], "total": 0}
    responses = [
        client.get(detail, headers=intruder.headers),
        client.patch(detail, json={"bank_iban": OTHER_IBAN}, headers=intruder.headers),
        client.post(f"{detail}/verify-bank-account", json=VERIFICATION, headers=intruder.headers),
    ]
    missing = client.get(f"{URL}/{uuid4()}", headers=intruder.headers)
    for response in responses:
        assert response.status_code == 404
        # Same answer as for an unknown ID: it does not reveal that the supplier exists.
        assert response.json() == missing.json()
    assert len(audit_events(db, supplier["id"])) == 1
