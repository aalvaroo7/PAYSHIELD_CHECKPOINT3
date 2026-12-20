"""Requests shared by the payment request and approval tests."""

from sqlalchemy import select

from app.models.entities import AuditEvent

URL = "/api/v1/payment-requests"
SUPPLIERS = "/api/v1/suppliers"
IBAN = "ES0011112222333344441234"
OTHER_IBAN = "ES0011112222333344445678"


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
