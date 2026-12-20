from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.errors import register_error_handlers
from tests.helpers import payload, post


def test_unexpected_error_does_not_reveal_details(caplog) -> None:
    app = FastAPI()
    register_error_handlers(app)

    @app.get("/boom")
    def boom() -> None:
        raise RuntimeError("internal secret")

    response = TestClient(app, raise_server_exceptions=False).get("/boom")
    assert response.status_code == 500
    assert response.json()["error"]["code"] == "INTERNAL_ERROR"
    assert "secret" not in response.text + caplog.text


def test_values_the_database_cannot_store_are_invalid_data(client, db, company) -> None:
    headers = company.operator.headers
    responses = [
        client.post("/api/v1/suppliers", json={"supplier_code": "A", "legal_name": "a\x00b"}, headers=headers),
        client.get("/api/v1/suppliers", params={"search": "\x00"}, headers=headers),
        client.get("/api/v1/payment-requests", params={"offset": 10**30}, headers=headers),
        # It grows when normalized: the capital letter of "ß" is "SS".
        post(client, company.operator, json=payload(company.supplier_id, invoice_number="ß" * 80)),
    ]
    assert [(item.status_code, item.json()["error"]["code"]) for item in responses] == [(422, "VALIDATION_ERROR")] * 4
