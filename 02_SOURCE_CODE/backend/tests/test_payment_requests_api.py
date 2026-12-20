from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

import pytest
from sqlalchemy import select, update

from app.models.entities import AuditEvent, Organization, PaymentRequest

URL = "/api/v1/payment-requests"
SUPPLIERS = "/api/v1/suppliers"
IBAN = "ES0011112222333344441234"
OTHER_IBAN = "ES0011112222333344445678"


@pytest.fixture
def company(client, make_actor):
    """Organization A with its people and one supplier whose account is verified."""
    operator, approver = make_actor("OPERATOR"), make_actor("APPROVER")
    supplier_id = create_supplier(client, operator)
    verify_pending_account(client, approver, supplier_id)
    return SimpleNamespace(operator=operator, approver=approver, supplier_id=supplier_id)


def create_supplier(client, operator, code: str = "SUP-001") -> str:
    payload = {
        "supplier_code": code,
        "legal_name": f"Proveedor {code}",
        "bank_account": {"account_holder": "Titular", "iban": IBAN},
    }
    response = client.post(SUPPLIERS, json=payload, headers=operator.headers)
    assert response.status_code == 201, response.text
    return response.json()["id"]


def verify_pending_account(client, approver, supplier_id: str) -> None:
    supplier = client.get(f"{SUPPLIERS}/{supplier_id}", headers=approver.headers).json()
    response = client.post(
        f"{SUPPLIERS}/{supplier_id}/bank-accounts/{supplier['pending_account']['id']}/verification",
        json={"result": "VERIFIED", "verification_method": "PHONE_CALL", "note": "Comprobado."},
        headers=approver.headers,
    )
    assert response.status_code == 200, response.text


def payload(supplier_id: str, **overrides) -> dict:
    return {
        "supplier_id": supplier_id,
        "invoice_number": "F-2026/001",
        "amount": "1200.50",
        "currency": "EUR",
        "invoice_date": "2026-12-01",
        "due_date": "2026-12-31",
        "beneficiary_iban": IBAN,
    } | overrides


def post(client, actor, path: str = "", json: dict | None = None):
    return client.post(f"{URL}{path}", json=json, headers=actor.headers)


def create(client, actor, supplier_id: str, **overrides) -> dict:
    response = post(client, actor, json=payload(supplier_id, **overrides))
    assert response.status_code == 201, response.text
    return response.json()


def submit(client, actor, supplier_id: str, **overrides) -> dict:
    response = post(client, actor, f"/{create(client, actor, supplier_id, **overrides)['id']}/submit")
    assert response.status_code == 200, response.text
    return response.json()


def event_types(db, entity_id: str) -> list[str]:
    query = select(AuditEvent.event_type).where(AuditEvent.entity_id == entity_id).order_by(AuditEvent.created_at)
    return list(db.scalars(query))


# --- Drafts ---


def test_create_draft(client, db, company) -> None:
    draft = create(client, company.operator, company.supplier_id, beneficiary_iban="es00 1111 2222 3333 4444 1234")
    assert (draft["status"], draft["amount"], draft["assessments"]) == ("DRAFT", "1200.50", [])
    assert draft["beneficiary_iban_masked"] == "ES** **** **** **** **** 1234"
    assert draft["created_by"] == str(company.operator.user.id)

    for url in (URL, f"{URL}/{draft['id']}"):
        response = client.get(url, headers=company.approver.headers)
        assert response.status_code == 200
        assert IBAN not in response.text
    event = db.scalar(select(AuditEvent).where(AuditEvent.entity_id == draft["id"]))
    assert event.event_type == "PAYMENT_REQUEST_CREATED"
    assert IBAN not in str(event.metadata_json)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("amount", "0"),
        ("amount", "-1"),
        ("amount", "1.001"),
        ("amount", "10000000000.00"),
        ("amount", "NaN"),
        ("currency", "USD"),
        ("beneficiary_iban", "ES00MAL"),
        ("invoice_number", " -/- "),
        ("invoice_date", "ayer"),
        ("status", "APPROVED"),
        ("created_by", str(uuid4())),
    ],
)
def test_create_rejects_invalid_data(client, company, field, value) -> None:
    response = post(client, company.operator, json=payload(company.supplier_id, **{field: value}))
    assert response.status_code == 422
    assert list(response.json()["error"]["details"]["fields"]) == [field]


def test_due_date_cannot_precede_the_invoice(client, company) -> None:
    response = post(client, company.operator, json=payload(company.supplier_id, due_date="2026-11-30"))
    assert (response.status_code, response.json()["error"]["code"]) == (400, "INVALID_DUE_DATE")


def test_inactive_supplier_is_rejected(client, company) -> None:
    headers = company.operator.headers
    draft = create(client, company.operator, company.supplier_id)
    client.patch(f"{SUPPLIERS}/{company.supplier_id}", json={"is_active": False}, headers=headers)
    for response in (
        post(client, company.operator, json=payload(company.supplier_id, invoice_number="F-2")),
        post(client, company.operator, f"/{draft['id']}/submit"),
    ):
        assert (response.status_code, response.json()["error"]["code"]) == (409, "SUPPLIER_INACTIVE")


def test_edit_draft(client, db, company) -> None:
    draft = create(client, company.operator, company.supplier_id)
    other_supplier = create_supplier(client, company.operator, "SUP-002")
    changes = {"amount": "99.90", "due_date": None, "supplier_id": other_supplier}
    response = client.patch(f"{URL}/{draft['id']}", json=changes, headers=company.operator.headers)
    assert response.status_code == 200, response.text
    body = response.json()
    assert (body["amount"], body["due_date"], body["supplier_name"]) == ("99.90", None, "Proveedor SUP-002")
    assert event_types(db, draft["id"]) == ["PAYMENT_REQUEST_CREATED", "PAYMENT_REQUEST_UPDATED"]


def test_only_the_creator_edits_or_submits(client, make_actor, company) -> None:
    draft = create(client, company.operator, company.supplier_id)
    colleague = make_actor("OPERATOR", name="colleague")
    edited = client.patch(f"{URL}/{draft['id']}", json={"amount": "1"}, headers=colleague.headers)
    submitted = post(client, colleague, f"/{draft['id']}/submit")
    for response in (edited, submitted):
        assert (response.status_code, response.json()["error"]["code"]) == (403, "NOT_REQUEST_CREATOR")


def test_submitted_request_is_immutable(client, company) -> None:
    request = submit(client, company.operator, company.supplier_id)
    edited = client.patch(f"{URL}/{request['id']}", json={"amount": "1"}, headers=company.operator.headers)
    again = post(client, company.operator, f"/{request['id']}/submit")
    for response in (edited, again):
        assert (response.status_code, response.json()["error"]["code"]) == (409, "PAYMENT_REQUEST_NOT_DRAFT")


# --- R03: duplicates ---


def test_duplicate_invoice_conflicts_and_the_attempt_is_audited(client, db, make_actor, company) -> None:
    draft = create(client, company.operator, company.supplier_id)
    duplicate = post(client, company.operator, json=payload(company.supplier_id, invoice_number="f 2026 001"))
    assert (duplicate.status_code, duplicate.json()["error"]["code"]) == (409, "DUPLICATE_PAYMENT_REQUEST")
    assert client.get(URL, headers=company.operator.headers).json()["total"] == 1
    assert event_types(db, draft["id"])[-1] == "PAYMENT_REQUEST_DUPLICATE_ATTEMPT"

    second = create(client, company.operator, company.supplier_id, invoice_number="F-2")
    renamed = client.patch(
        f"{URL}/{second['id']}", json={"invoice_number": "F2026001"}, headers=company.operator.headers
    )
    assert renamed.status_code == 409

    # The same number is valid for another supplier and for another organization.
    create(client, company.operator, create_supplier(client, company.operator, "SUP-002"))
    foreigner = make_actor("OPERATOR", organization="B")
    create(client, foreigner, create_supplier(client, foreigner))


def test_rejected_invoice_can_be_presented_again(client, db, company) -> None:
    first = create(client, company.operator, company.supplier_id)
    db.execute(update(PaymentRequest).where(PaymentRequest.id == first["id"]).values(status="REJECTED"))
    db.commit()
    create(client, company.operator, company.supplier_id)
    assert post(client, company.operator, json=payload(company.supplier_id)).status_code == 409


# --- Assessment ---


def test_submit_without_findings_waits_for_approval(client, db, company) -> None:
    request = submit(client, company.operator, company.supplier_id)
    assert request["status"] == "PENDING_APPROVAL"
    assert request["submitted_at"] is not None
    (assessment,) = request["assessments"]
    assert (assessment["decision"], assessment["required_approvals"]) == ("ALLOW_TO_APPROVAL", 1)
    assert event_types(db, request["id"]) == [
        "PAYMENT_REQUEST_CREATED",
        "PAYMENT_REQUEST_SUBMITTED",
        "PAYMENT_REQUEST_ASSESSED",
    ]


def test_threshold_belongs_to_the_organization(client, db, company) -> None:
    request = submit(client, company.operator, company.supplier_id, amount="5000.00")
    assert request["assessments"][0]["required_approvals"] == 2
    organization = db.get(Organization, company.operator.user.organization_id)
    organization.approval_threshold_eur = Decimal("100")
    db.commit()
    request = submit(client, company.operator, company.supplier_id, amount="100", invoice_number="F-2")
    assert request["assessments"][0]["required_approvals"] == 2


def test_iban_mismatch_blocks(client, db, company) -> None:
    request = submit(client, company.operator, company.supplier_id, beneficiary_iban=OTHER_IBAN)
    assert request["status"] == "BLOCKED"
    assert [finding["code"] for finding in request["assessments"][0]["findings"]] == ["IBAN_MISMATCH"]
    assert event_types(db, request["id"])[-1] == "PAYMENT_REQUEST_BLOCKED"


def test_blocked_request_advances_only_after_the_cause_is_resolved(client, db, company) -> None:
    supplier_id = create_supplier(client, company.operator, "SUP-002")
    request = submit(client, company.operator, supplier_id)
    assert request["status"] == "BLOCKED"
    assert request["assessments"][0]["findings"][0]["code"] == "UNVERIFIED_BANK_ACCOUNT"

    still_blocked = post(client, company.operator, f"/{request['id']}/reassess").json()
    assert (still_blocked["status"], len(still_blocked["assessments"])) == ("BLOCKED", 2)

    verify_pending_account(client, company.approver, supplier_id)
    response = post(client, company.operator, f"/{request['id']}/reassess")
    assert response.json()["status"] == "PENDING_APPROVAL"
    decisions = [item["decision"] for item in response.json()["assessments"]]
    assert decisions == ["ALLOW_TO_APPROVAL", "BLOCK", "BLOCK"]
    assert event_types(db, request["id"])[-1] == "PAYMENT_REQUEST_REASSESSED"

    again = post(client, company.operator, f"/{request['id']}/reassess")
    assert (again.status_code, again.json()["error"]["code"]) == (409, "PAYMENT_REQUEST_NOT_BLOCKED")


# --- Queries, roles and isolation ---


def test_filters_and_pagination(client, company) -> None:
    create(client, company.operator, company.supplier_id)
    other = create_supplier(client, company.operator, "SUP-002")
    blocked = submit(client, company.operator, other)

    def ids(**params) -> tuple[list[str], int]:
        body = client.get(URL, params=params, headers=company.operator.headers).json()
        return [item["id"] for item in body["items"]], body["total"]

    assert ids(status="BLOCKED") == ids(supplier_id=other) == ([blocked["id"]], 1)
    assert ids(status="BLOCKED", supplier_id=company.supplier_id) == ([], 0)
    # Most recent first.
    assert ids(limit=1) == ([blocked["id"]], 2)
    assert client.get(URL, params={"status": "X"}, headers=company.operator.headers).status_code == 422


def test_approver_and_auditor_only_read(client, make_actor, company) -> None:
    draft = create(client, company.operator, company.supplier_id)
    for actor in (company.approver, make_actor("AUDITOR")):
        assert client.get(f"{URL}/{draft['id']}", headers=actor.headers).status_code == 200
        responses = [
            post(client, actor, json=payload(company.supplier_id, invoice_number="F-2")),
            client.patch(f"{URL}/{draft['id']}", json={"amount": "1"}, headers=actor.headers),
            post(client, actor, f"/{draft['id']}/submit"),
            post(client, actor, f"/{draft['id']}/reassess"),
        ]
        assert [response.status_code for response in responses] == [403] * 4


def test_other_organization_has_no_access(client, make_actor, company) -> None:
    draft = create(client, company.operator, company.supplier_id)
    intruder = make_actor("OPERATOR", organization="B")
    assert client.get(URL, headers=intruder.headers).json() == {"items": [], "total": 0}
    responses = [
        client.get(f"{URL}/{draft['id']}", headers=intruder.headers),
        client.patch(f"{URL}/{draft['id']}", json={"amount": "1"}, headers=intruder.headers),
        post(client, intruder, f"/{draft['id']}/submit"),
        post(client, intruder, f"/{draft['id']}/reassess"),
        post(client, intruder, json=payload(company.supplier_id)),
    ]
    assert [response.status_code for response in responses] == [404] * 5
