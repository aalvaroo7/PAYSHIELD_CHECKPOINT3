import pytest
from sqlalchemy import select

from app.models.entities import AuditEvent, User
from tests.helpers import IBAN, OTHER_IBAN, SUPPLIERS, create, create_supplier, event_types, post, submit

USERS = "/api/v1/users"
ORGANIZATION = "/api/v1/organization"
SUMMARY = "/api/v1/dashboard/summary"
AUDIT = "/api/v1/audit-events"
LOGIN = "/api/v1/auth/login"
PASSWORD = "una-clave-de-prueba"


def user_payload(**overrides) -> dict:
    person = {"full_name": "Nueva Persona", "email": "nueva@a.local", "role": "OPERATOR", "password": PASSWORD}
    return person | overrides


def login(client, email: str):
    return client.post(LOGIN, json={"email": email, "password": PASSWORD})


# --- Users (TC-027) ---


def test_admin_creates_a_user_who_can_log_in(client, db, make_actor) -> None:
    admin = make_actor("ADMIN")
    response = client.post(USERS, json=user_payload(email=" Nueva@A.local "), headers=admin.headers)
    assert response.status_code == 201, response.text
    user = response.json()
    assert (user["email"], user["role"], user["is_active"]) == ("nueva@a.local", "OPERATOR", True)
    assert PASSWORD not in response.text and "password" not in response.text

    session = login(client, "NUEVA@a.local").json()
    assert session["organization_id"] == str(admin.user.organization_id)
    event = db.scalar(select(AuditEvent).where(AuditEvent.entity_id == user["id"]))
    assert (event.event_type, event.metadata_json) == ("USER_CREATED", {"role": "OPERATOR"})


def test_deactivation_takes_effect_immediately_and_is_reversible(client, db, make_actor) -> None:
    admin = make_actor("ADMIN")
    user_id = client.post(USERS, json=user_payload(), headers=admin.headers).json()["id"]
    headers = {"Cookie": f"payshield_session={login(client, 'nueva@a.local').cookies['payshield_session']}"}
    client.cookies.clear()
    assert client.get(SUMMARY, headers=headers).status_code == 200

    response = client.patch(f"{USERS}/{user_id}", json={"is_active": False}, headers=admin.headers)
    assert response.json()["is_active"] is False
    assert client.get(SUMMARY, headers=headers).status_code == 401
    assert login(client, "nueva@a.local").status_code == 401

    client.patch(f"{USERS}/{user_id}", json={"is_active": True}, headers=admin.headers)
    assert login(client, "nueva@a.local").status_code == 200
    assert event_types(db, user_id) == ["USER_CREATED", "USER_DEACTIVATED", "USER_REACTIVATED"]


def test_admin_cannot_deactivate_their_own_account(client, make_actor) -> None:
    admin = make_actor("ADMIN")
    response = client.patch(f"{USERS}/{admin.user.id}", json={"is_active": False}, headers=admin.headers)
    assert (response.status_code, response.json()["error"]["code"]) == (403, "SELF_DEACTIVATION_NOT_ALLOWED")


def test_email_is_unique_across_organizations(client, make_actor) -> None:
    client.post(USERS, json=user_payload(), headers=make_actor("ADMIN").headers)
    other = make_actor("ADMIN", organization="B")
    response = client.post(USERS, json=user_payload(email="NUEVA@a.local"), headers=other.headers)
    assert (response.status_code, response.json()["error"]["code"]) == (409, "EMAIL_NOT_AVAILABLE")
    assert login(client, "nueva@a.local").status_code == 200


@pytest.mark.parametrize(
    ("field", "value"),
    [("role", "ROOT"), ("password", "corta"), ("email", "sin-arroba"), ("full_name", "  "), ("organization_id", "x")],
)
def test_user_validation(client, make_actor, field, value) -> None:
    response = client.post(USERS, json=user_payload(**{field: value}), headers=make_actor("ADMIN").headers)
    assert response.status_code == 422
    assert list(response.json()["error"]["details"]["fields"]) == [field]


# --- Threshold (TC-028) ---


def test_threshold_change_is_audited_and_applied(client, db, make_actor, company) -> None:
    admin = make_actor("ADMIN")
    assert client.get(ORGANIZATION, headers=admin.headers).json()["approval_threshold_eur"] == "5000.00"
    for _ in range(2):  # Repeating the same value is not a change.
        response = client.patch(ORGANIZATION, json={"approval_threshold_eur": "1000"}, headers=admin.headers)
        assert (response.status_code, response.json()["approval_threshold_eur"]) == (200, "1000.00")
    (event,) = db.scalars(select(AuditEvent).where(AuditEvent.event_type == "APPROVAL_THRESHOLD_CHANGED"))
    assert event.metadata_json == {"previous_threshold": "5000.00", "new_threshold": "1000.00"}

    request = submit(client, company.operator, company.supplier_id, amount="1000")
    assert request["assessments"][0]["required_approvals"] == 2


@pytest.mark.parametrize("value", ["0", "-5", "1.001", "muchos", None])
def test_invalid_threshold(client, make_actor, value) -> None:
    body = {"approval_threshold_eur": value}
    assert client.patch(ORGANIZATION, json=body, headers=make_actor("ADMIN").headers).status_code == 422


# --- Dashboard (TC-029) ---


def test_summary_counts_only_the_data_of_the_organization(client, make_actor, company) -> None:
    create(client, company.operator, company.supplier_id, invoice_number="F-1")
    submit(client, company.operator, company.supplier_id, invoice_number="F-2")
    second = submit(client, company.operator, company.supplier_id, invoice_number="F-3", amount="5000")
    post(client, company.approver, f"/{second['id']}/approve", json={})
    submit(client, company.operator, company.supplier_id, invoice_number="F-4", beneficiary_iban=OTHER_IBAN)
    approved = submit(client, company.operator, company.supplier_id, invoice_number="F-5")
    post(client, company.approver, f"/{approved['id']}/approve", json={})
    rejected = submit(client, company.operator, company.supplier_id, invoice_number="F-6")
    post(client, company.approver, f"/{rejected['id']}/reject", json={"reason": "No procede."})
    create_supplier(client, company.operator, "SUP-002")
    foreigner = make_actor("OPERATOR", organization="B")
    create_supplier(client, foreigner)

    body = client.get(SUMMARY, headers=make_actor("AUDITOR").headers).json()
    assert body.pop("audit_events") > 0
    assert body == {
        "drafts": 1,
        "pending_approval": 2,
        "blocked": 1,
        "approved": 1,
        "rejected": 1,
        "pending_bank_accounts": 1,
        "suppliers": 2,
        "active_users": 3,
    }


# --- Audit ---


def test_history_can_be_reconstructed(client, make_actor, company) -> None:
    request = submit(client, company.operator, company.supplier_id)
    auditor = make_actor("AUDITOR")
    body = client.get(AUDIT, headers=auditor.headers).json()
    assert body["total"] == len(body["items"]) == 6
    assert IBAN not in str(body)
    newest = body["items"][0]
    assert (newest["event_type"], newest["actor_name"], newest["entity_label"]) == (
        "PAYMENT_REQUEST_ASSESSED",
        company.operator.user.full_name,
        "F-2026/001",
    )
    labels = {item["entity_type"]: item["entity_label"] for item in body["items"]}
    assert labels["supplier"] == labels["supplier_bank_account"] == "Proveedor SUP-001"

    def total(**params) -> int:
        return client.get(AUDIT, params=params, headers=auditor.headers).json()["total"]

    assert total(entity_type="supplier_bank_account") == 2
    assert total(entity_id=request["id"]) == 3
    page = client.get(AUDIT, params={"limit": 1, "offset": 5}, headers=auditor.headers).json()
    assert [item["event_type"] for item in page["items"]] == ["SUPPLIER_CREATED"]


def test_events_cannot_be_modified_through_the_api(client, make_actor, company) -> None:
    headers = make_actor("ADMIN").headers
    for method in ("POST", "PUT", "PATCH", "DELETE"):
        assert client.request(method, AUDIT, headers=headers).status_code == 405


# --- Roles and isolation ---


def test_access_by_role(client, make_actor) -> None:
    allowed = {USERS: {"ADMIN"}, ORGANIZATION: {"ADMIN"}, AUDIT: {"ADMIN", "AUDITOR"}}
    for role in ("ADMIN", "OPERATOR", "APPROVER", "AUDITOR"):
        headers = make_actor(role).headers
        assert client.get(SUMMARY, headers=headers).status_code == 200
        for url, roles in allowed.items():
            assert client.get(url, headers=headers).status_code == (200 if role in roles else 403)
        if role != "ADMIN":
            assert client.post(USERS, json=user_payload(), headers=headers).status_code == 403
            body = {"approval_threshold_eur": "1"}
            assert client.patch(ORGANIZATION, json=body, headers=headers).status_code == 403


def test_administration_is_isolated_by_organization(client, db, make_actor, company) -> None:
    outsider = make_actor("ADMIN", organization="B")
    users = client.get(USERS, headers=outsider.headers).json()
    assert [user["id"] for user in users] == [str(outsider.user.id)]
    target = f"{USERS}/{company.operator.user.id}"
    assert client.patch(target, json={"is_active": False}, headers=outsider.headers).status_code == 404
    assert db.scalar(select(User.is_active).where(User.id == company.operator.user.id)) is True
    assert client.get(AUDIT, headers=outsider.headers).json() == {"items": [], "total": 0}

    client.patch(ORGANIZATION, json={"approval_threshold_eur": "1"}, headers=outsider.headers)
    admin = make_actor("ADMIN")
    assert client.get(ORGANIZATION, headers=admin.headers).json()["approval_threshold_eur"] == "5000.00"
    assert client.get(SUPPLIERS, headers=outsider.headers).json()["total"] == 0
