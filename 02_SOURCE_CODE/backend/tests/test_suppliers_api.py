from uuid import uuid4

import pytest
from sqlalchemy import select

from app.core.security import hash_password
from app.models.entities import AuditEvent

URL = "/api/v1/suppliers"
IBAN = "ES0011112222333344441234"
OTHER_IBAN = "ES0011112222333344445678"
VERIFICATION = {
    "result": "VERIFIED",
    "verification_method": "KNOWN_CONTACT_CHANNEL",
    "note": "Llamada al contacto conocido.",
}


def account_payload(**overrides) -> dict:
    return {"account_holder": "Proveedor Demo S.L.", "iban": IBAN} | overrides


def supplier_payload(**overrides) -> dict:
    return {
        "supplier_code": "SUP-001",
        "legal_name": "Proveedor Demo S.L.",
        "contact_email": "contacto@example.invalid",
        "bank_account": account_payload(),
    } | overrides


def create(client, actor, **overrides) -> dict:
    response = client.post(URL, json=supplier_payload(**overrides), headers=actor.headers)
    assert response.status_code == 201, response.text
    return response.json()


def register(client, actor, supplier_id: str, iban: str = OTHER_IBAN) -> dict:
    response = client.post(
        f"{URL}/{supplier_id}/bank-accounts", json=account_payload(iban=iban), headers=actor.headers
    )
    assert response.status_code == 201, response.text
    return response.json()


def verify(client, actor, supplier_id: str, account_id: str, **overrides):
    return client.post(
        f"{URL}/{supplier_id}/bank-accounts/{account_id}/verification",
        json=VERIFICATION | overrides,
        headers=actor.headers,
    )


def audit_events(db, entity_id: str) -> list[AuditEvent]:
    query = select(AuditEvent).where(AuditEvent.entity_id == entity_id).order_by(AuditEvent.created_at)
    return list(db.scalars(query))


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
    operator = make_actor("OPERATOR")
    supplier = create(client, operator, bank_account=account_payload(iban="es00 1111 2222 3333 4444 1234"))
    account = supplier["pending_account"]
    assert account["iban_masked"] == "ES** **** **** **** **** 1234"
    assert account["status"] == "PENDING_VERIFICATION"
    assert supplier["active_account"] is None

    detail = f"{URL}/{supplier['id']}"
    for url in (URL, detail, f"{detail}/bank-accounts"):
        response = client.get(url, headers=operator.headers)
        assert response.status_code == 200
        assert IBAN not in response.text

    (created,) = audit_events(db, supplier["id"])
    (registered,) = audit_events(db, account["id"])
    assert (created.event_type, created.actor_user_id) == ("SUPPLIER_CREATED", operator.user.id)
    assert (registered.event_type, registered.actor_user_id) == ("BANK_ACCOUNT_REGISTERED", operator.user.id)
    assert IBAN not in str(registered.metadata_json)


def test_supplier_can_be_created_without_account(client, make_actor) -> None:
    operator = make_actor("OPERATOR")
    supplier = create(client, operator, bank_account=None, tax_id="B00000000", contact_phone="600 000 000")
    assert (supplier["active_account"], supplier["pending_account"]) == (None, None)
    assert (supplier["tax_id"], supplier["contact_phone"]) == ("B00000000", "600 000 000")


def test_duplicate_code_conflicts_only_inside_the_organization(client, make_actor) -> None:
    admin = make_actor("ADMIN")
    create(client, admin)
    response = client.post(URL, json=supplier_payload(), headers=admin.headers)
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "SUPPLIER_CODE_EXISTS"
    create(client, make_actor("ADMIN", organization="B"))


@pytest.mark.parametrize(
    ("overrides", "field"),
    [
        ({"bank_account": account_payload(iban="ES00SECRET")}, "bank_account.iban"),
        ({"bank_account": account_payload(status="VERIFIED")}, "bank_account.status"),
        ({"legal_name": "   "}, "legal_name"),
        ({"contact_email": "no-es-un-email"}, "contact_email"),
        ({"organization_id": str(uuid4())}, "organization_id"),
    ],
)
def test_create_rejects_invalid_data_without_echoing_it(client, make_actor, overrides, field) -> None:
    response = client.post(URL, json=supplier_payload(**overrides), headers=make_actor("ADMIN").headers)
    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "VALIDATION_ERROR"
    assert list(error["details"]["fields"]) == [field]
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


def test_every_role_reads_but_only_admin_and_operator_write(client, make_actor) -> None:
    supplier = create(client, make_actor("OPERATOR"), bank_account=None)
    detail = f"{URL}/{supplier['id']}"
    for role, allowed in (("ADMIN", True), ("OPERATOR", True), ("APPROVER", False), ("AUDITOR", False)):
        headers = make_actor(role, name="other").headers
        for url in (URL, detail, f"{detail}/bank-accounts"):
            assert client.get(url, headers=headers).status_code == 200
        new = client.post(URL, json=supplier_payload(supplier_code=role), headers=headers)
        assert new.status_code == (201 if allowed else 403)
        target = f"{URL}/{new.json()['id']}" if allowed else detail
        assert client.patch(target, json={"legal_name": "X"}, headers=headers).status_code == (200 if allowed else 403)
        if not allowed:
            response = client.post(f"{detail}/bank-accounts", json=account_payload(), headers=headers)
            assert response.status_code == 403


def test_only_approver_can_verify(client, make_actor) -> None:
    supplier = create(client, make_actor("OPERATOR"))
    account_id = supplier["pending_account"]["id"]
    for role in ("ADMIN", "OPERATOR", "AUDITOR"):
        assert verify(client, make_actor(role, name="other"), supplier["id"], account_id).status_code == 403
    assert verify(client, make_actor("APPROVER"), supplier["id"], account_id).status_code == 200


def test_anonymous_requests_are_rejected(client) -> None:
    response = client.get(URL)
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHORIZED"


# --- Update ---


def test_update_is_audited_and_does_not_touch_the_account(client, db, make_actor) -> None:
    operator = make_actor("OPERATOR")
    supplier = create(client, operator)
    detail = f"{URL}/{supplier['id']}"
    changes = {"legal_name": "Nuevo nombre", "contact_email": None}
    body = client.patch(detail, json=changes, headers=operator.headers).json()
    assert (body["legal_name"], body["contact_email"]) == ("Nuevo nombre", None)
    assert body["pending_account"] == supplier["pending_account"]

    event = audit_events(db, body["id"])[-1]
    assert event.event_type == "SUPPLIER_UPDATED"
    assert event.metadata_json == {"changed_fields": ["contact_email", "legal_name"]}


def test_update_without_changes_is_not_audited(client, db, make_actor) -> None:
    operator = make_actor("OPERATOR")
    supplier = create(client, operator)
    same = {"legal_name": supplier["legal_name"]}
    assert client.patch(f"{URL}/{supplier['id']}", json=same, headers=operator.headers).status_code == 200
    assert len(audit_events(db, supplier["id"])) == 1


@pytest.mark.parametrize("change", [{"legal_name": None}, {"bank_iban": OTHER_IBAN}, {"bank_account": None}])
def test_update_rejects_null_name_and_account_fields(client, make_actor, change) -> None:
    operator = make_actor("OPERATOR")
    detail = f"{URL}/{create(client, operator)['id']}"
    assert client.patch(detail, json=change, headers=operator.headers).status_code == 422


# --- Bank accounts ---


def test_new_account_replaces_the_active_one_only_after_verification(client, db, make_actor) -> None:
    operator, approver = make_actor("OPERATOR"), make_actor("APPROVER")
    supplier = create(client, operator)
    detail = f"{URL}/{supplier['id']}"
    first = verify(client, approver, supplier["id"], supplier["pending_account"]["id"]).json()
    assert (first["status"], first["verified_by"]) == ("VERIFIED", str(approver.user.id))
    assert (first["verification_method"], first["verification_note"]) == (
        VERIFICATION["verification_method"],
        VERIFICATION["note"],
    )

    second = register(client, operator, supplier["id"])
    body = client.get(detail, headers=operator.headers).json()
    assert (body["active_account"]["id"], body["pending_account"]["id"]) == (first["id"], second["id"])

    assert verify(client, approver, supplier["id"], second["id"]).status_code == 200
    body = client.get(detail, headers=operator.headers).json()
    assert (body["active_account"]["id"], body["pending_account"]) == (second["id"], None)
    history = client.get(f"{detail}/bank-accounts", headers=operator.headers).json()
    assert [(item["id"], item["status"]) for item in history] == [
        (second["id"], "VERIFIED"),
        (first["id"], "SUPERSEDED"),
    ]

    event = audit_events(db, second["id"])[-1]
    assert (event.event_type, event.actor_user_id) == ("BANK_ACCOUNT_VERIFIED", approver.user.id)
    assert event.metadata_json["superseded_account_id"] == first["id"]
    assert OTHER_IBAN not in str(event.metadata_json)


def test_rejected_account_keeps_the_previous_one_active(client, db, make_actor) -> None:
    operator, approver = make_actor("OPERATOR"), make_actor("APPROVER")
    supplier = create(client, operator)
    first_id = supplier["pending_account"]["id"]
    verify(client, approver, supplier["id"], first_id)
    second = register(client, operator, supplier["id"])

    rejected = verify(client, approver, supplier["id"], second["id"], result="REJECTED")
    assert (rejected.status_code, rejected.json()["status"]) == (200, "REJECTED")
    body = client.get(f"{URL}/{supplier['id']}", headers=operator.headers).json()
    assert (body["active_account"]["id"], body["pending_account"]) == (first_id, None)
    assert audit_events(db, second["id"])[-1].event_type == "BANK_ACCOUNT_REJECTED"
    # A rejected request does not prevent a new one.
    register(client, operator, supplier["id"])


def test_only_one_pending_account_and_one_decision_per_account(client, make_actor) -> None:
    operator, approver = make_actor("OPERATOR"), make_actor("APPROVER")
    supplier = create(client, operator)
    url = f"{URL}/{supplier['id']}/bank-accounts"
    second = client.post(url, json=account_payload(iban=OTHER_IBAN), headers=operator.headers)
    assert second.status_code == 409
    assert second.json()["error"]["code"] == "BANK_ACCOUNT_CHANGE_PENDING"

    account_id = supplier["pending_account"]["id"]
    assert verify(client, approver, supplier["id"], account_id, note=" ").status_code == 422
    assert verify(client, approver, supplier["id"], account_id).status_code == 200
    repeated = verify(client, approver, supplier["id"], account_id, result="REJECTED")
    assert repeated.status_code == 409
    assert repeated.json()["error"]["code"] == "BANK_ACCOUNT_NOT_PENDING"


def test_requester_cannot_verify_even_after_becoming_approver(client, db, make_actor) -> None:
    requester = make_actor("OPERATOR")
    supplier = create(client, requester)
    requester.user.role = "APPROVER"
    db.commit()
    response = verify(client, requester, supplier["id"], supplier["pending_account"]["id"])
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "SELF_VERIFICATION_NOT_ALLOWED"


# --- Organization isolation (T-007) ---


def test_other_organization_cannot_see_or_modify_a_supplier(client, db, make_actor) -> None:
    supplier = create(client, make_actor("OPERATOR", organization="A"))
    account_id = supplier["pending_account"]["id"]
    intruder = make_actor("OPERATOR", organization="B")
    approver = make_actor("APPROVER", organization="B")
    detail = f"{URL}/{supplier['id']}"

    assert client.get(URL, headers=intruder.headers).json() == {"items": [], "total": 0}
    responses = [
        client.get(detail, headers=intruder.headers),
        client.patch(detail, json={"legal_name": "X"}, headers=intruder.headers),
        client.get(f"{detail}/bank-accounts", headers=intruder.headers),
        client.post(f"{detail}/bank-accounts", json=account_payload(), headers=intruder.headers),
        verify(client, approver, supplier["id"], account_id),
    ]
    missing = client.get(f"{URL}/{uuid4()}", headers=intruder.headers)
    for response in responses:
        assert response.status_code == 404
        # Same answer as for an unknown ID: it does not reveal that the supplier exists.
        assert response.json() == missing.json()

    # Using a supplier of their own does not give access to a foreign account either.
    own = create(client, intruder)
    assert verify(client, approver, own["id"], account_id).status_code == 404
    assert len(audit_events(db, supplier["id"])) == len(audit_events(db, account_id)) == 1
