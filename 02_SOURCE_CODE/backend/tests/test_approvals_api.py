from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

import pytest

from app.models.entities import Organization
from tests.helpers import (
    IBAN,
    OTHER_IBAN,
    SUPPLIERS,
    URL,
    create,
    event_types,
    payload,
    post,
    submit,
    verify_pending_account,
)

REASON = {"reason": "Los datos no se han podido confirmar."}


def approve(client, actor, request: dict, note: str | None = None):
    return post(client, actor, f"/{request['id']}/approve", json={"note": note})


def reject(client, actor, request: dict, body: dict = REASON):
    return post(client, actor, f"/{request['id']}/reject", json=body)


def error(response) -> tuple[int, str]:
    return response.status_code, response.json()["error"]["code"]


def change_account(client, company, iban: str) -> None:
    body = {"account_holder": "Titular", "iban": iban}
    url = f"{SUPPLIERS}/{company.supplier_id}/bank-accounts"
    assert client.post(url, json=body, headers=company.operator.headers).status_code == 201
    verify_pending_account(client, company.approver, company.supplier_id)


# --- Approval ---


def test_one_approval_below_the_threshold(client, db, company) -> None:
    request = submit(client, company.operator, company.supplier_id, amount="4999.99")
    response = approve(client, company.approver, request, "Revisada.")
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["status"] == "APPROVED"
    (decision,) = body["decisions"]
    assert (decision["approver_id"], decision["decision"], decision["reason"]) == (
        str(company.approver.user.id),
        "APPROVED",
        "Revisada.",
    )
    assert event_types(db, request["id"])[-2:] == ["PAYMENT_REQUEST_REASSESSED", "PAYMENT_REQUEST_APPROVED"]


def test_threshold_requires_two_different_approvers(client, make_actor, company) -> None:
    request = submit(client, company.operator, company.supplier_id, amount="5000.00")
    assert approve(client, company.approver, request).json()["status"] == "PENDING_SECOND_APPROVAL"
    assert error(approve(client, company.approver, request)) == (409, "ALREADY_DECIDED")

    body = approve(client, make_actor("APPROVER", name="second"), request).json()
    assert (body["status"], len(body["decisions"])) == ("APPROVED", 2)


def test_creator_cannot_decide_even_after_becoming_approver(client, db, company) -> None:
    request = submit(client, company.operator, company.supplier_id)
    company.operator.user.role = "APPROVER"
    db.commit()
    for response in (approve(client, company.operator, request), reject(client, company.operator, request)):
        assert error(response) == (403, "SELF_APPROVAL_NOT_ALLOWED")


def test_only_approvers_decide(client, make_actor, company) -> None:
    request = submit(client, company.operator, company.supplier_id)
    for role in ("ADMIN", "OPERATOR", "AUDITOR"):
        actor = make_actor(role, name="other")
        assert approve(client, actor, request).status_code == 403
        assert reject(client, actor, request).status_code == 403


def test_drafts_blocked_and_final_requests_cannot_be_approved(client, company) -> None:
    draft = create(client, company.operator, company.supplier_id)
    assert error(approve(client, company.approver, draft)) == (409, "PAYMENT_REQUEST_NOT_PENDING")
    assert error(reject(client, company.approver, draft)) == (409, "PAYMENT_REQUEST_NOT_PENDING")

    blocked = submit(client, company.operator, company.supplier_id, invoice_number="F-2", beneficiary_iban=OTHER_IBAN)
    assert error(approve(client, company.approver, blocked)) == (409, "PAYMENT_REQUEST_BLOCKED")

    approved = submit(client, company.operator, company.supplier_id, invoice_number="F-3")
    approve(client, company.approver, approved)
    assert error(approve(client, company.approver, approved)) == (409, "PAYMENT_REQUEST_NOT_PENDING")
    assert error(reject(client, company.approver, approved)) == (409, "PAYMENT_REQUEST_NOT_PENDING")


# --- Assessment repeated before approving ---


def test_account_change_while_waiting_blocks_the_approval(client, db, company) -> None:
    request = submit(client, company.operator, company.supplier_id)
    change_account(client, company, OTHER_IBAN)
    assert error(approve(client, company.approver, request)) == (409, "PAYMENT_REQUEST_BLOCKED")

    body = client.get(f"{URL}/{request['id']}", headers=company.approver.headers).json()
    assert (body["status"], body["decisions"]) == ("BLOCKED", [])
    assert body["assessments"][0]["findings"][0]["code"] == "IBAN_MISMATCH"
    assert event_types(db, request["id"])[-1] == "PAYMENT_REQUEST_BLOCKED"


def test_first_approval_survives_a_temporary_block(client, make_actor, company) -> None:
    second = make_actor("APPROVER", name="second")
    request = submit(client, company.operator, company.supplier_id, amount="9000")
    approve(client, company.approver, request)
    change_account(client, company, OTHER_IBAN)
    assert error(approve(client, second, request)) == (409, "PAYMENT_REQUEST_BLOCKED")

    change_account(client, company, IBAN)
    reassessed = post(client, company.operator, f"/{request['id']}/reassess").json()
    assert reassessed["status"] == "PENDING_SECOND_APPROVAL"
    assert approve(client, second, request).json()["status"] == "APPROVED"


@pytest.mark.parametrize(("before", "after"), [("5000", "10000"), ("10000", "5000")])
def test_changing_the_threshold_never_relaxes_a_pending_request(client, db, company, before, after) -> None:
    organization = db.get(Organization, company.operator.user.organization_id)
    organization.approval_threshold_eur = Decimal(before)
    db.commit()
    request = submit(client, company.operator, company.supplier_id, amount="6000")
    organization.approval_threshold_eur = Decimal(after)
    db.commit()
    assert approve(client, company.approver, request).json()["status"] == "PENDING_SECOND_APPROVAL"


def test_inactive_supplier_prevents_approval_but_not_rejection(client, company) -> None:
    request = submit(client, company.operator, company.supplier_id)
    url = f"{SUPPLIERS}/{company.supplier_id}"
    client.patch(url, json={"is_active": False}, headers=company.operator.headers)
    assert error(approve(client, company.approver, request)) == (409, "SUPPLIER_INACTIVE")
    assert reject(client, company.approver, request).json()["status"] == "REJECTED"


# --- Rejection ---


def test_rejection_requires_a_reason(client, db, company) -> None:
    request = submit(client, company.operator, company.supplier_id)
    for body in ({}, {"reason": "  "}):
        assert reject(client, company.approver, request, body).status_code == 422
    response = reject(client, company.approver, request)
    assert (response.json()["status"], response.json()["decisions"][0]["reason"]) == ("REJECTED", REASON["reason"])
    assert event_types(db, request["id"])[-1] == "PAYMENT_REQUEST_REJECTED"


def test_mistyped_iban_is_corrected_by_rejecting_and_presenting_again(client, company) -> None:
    wrong = submit(client, company.operator, company.supplier_id, beneficiary_iban=OTHER_IBAN)
    assert wrong["status"] == "BLOCKED"
    assert post(client, company.operator, json=payload(company.supplier_id)).status_code == 409

    assert reject(client, company.approver, wrong).json()["status"] == "REJECTED"
    assert submit(client, company.operator, company.supplier_id)["status"] == "PENDING_APPROVAL"


# --- Isolation and concurrency ---


def test_other_organization_cannot_decide(client, make_actor, company) -> None:
    request = submit(client, company.operator, company.supplier_id)
    intruder = make_actor("APPROVER", organization="B")
    assert approve(client, intruder, request).status_code == 404
    assert reject(client, intruder, request).status_code == 404


def test_simultaneous_approvals_are_not_lost(client, make_actor, company) -> None:
    request = submit(client, company.operator, company.supplier_id, amount="9000")
    approvers = [company.approver, make_actor("APPROVER", name="second")]
    with ThreadPoolExecutor(2) as pool:
        responses = list(pool.map(lambda actor: approve(client, actor, request), approvers))
    assert [response.status_code for response in responses] == [200, 200]
    assert sorted(response.json()["status"] for response in responses) == ["APPROVED", "PENDING_SECOND_APPROVAL"]
