"""Measure NFR-PERF-01: 95th percentile below 2 seconds with 1,000 requests and 10 concurrent users.

It works in an organization of its own, so the demo data is not modified. Run it with the API started:
    docker compose exec backend python -m scripts.measure_performance
"""

import statistics
import sys
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

import httpx
from sqlalchemy import func, select

from app.db.session import SessionLocal
from app.db.tenancy import select_in_organization
from app.models.entities import PENDING_APPROVAL, PaymentRequest, Supplier
from app.schemas.suppliers import BankAccountCreate, SupplierCreate
from scripts.seed_demo import DEMO_PASSWORD, get_or_create_organization, get_or_create_user, seed_request, seed_supplier

API = "http://localhost:8000/api/v1"
REQUESTS = 1_000
ROUNDS = 30
TARGET_SECONDS = 2.0
ROLES = ["OPERATOR"] * 5 + ["APPROVER"] * 3 + ["AUDITOR"] * 2
IBAN = "ES0000000000000000001234"
OTHER_IBAN = "ES0000000000000000006666"


def prepare() -> tuple[list[tuple[str, str]], str, list[str]]:
    """Return the users, the supplier and the requests that can be approved, completing the data set if needed."""
    with SessionLocal() as db:
        organization = get_or_create_organization(db, "PayShield Rendimiento")
        users = [
            get_or_create_user(db, organization, f"Usuario {number}", f"rendimiento{number}@demo.local", role)
            for number, role in enumerate(ROLES)
        ]
        db.commit()
        operator, approver = users[0], users[ROLES.index("APPROVER")]
        account = BankAccountCreate(account_holder="Proveedor de prueba", iban=IBAN)
        data = SupplierCreate(supplier_code="PERF-001", legal_name="Proveedor de prueba", bank_account=account)
        seed_supplier(db, operator, data, verifier=approver)

        own_requests = select_in_organization(PaymentRequest, organization.id)
        existing = db.scalar(select(func.count()).select_from(own_requests.subquery()))
        for number in range(existing, REQUESTS):
            # One in ten is blocked, one in ten is a draft and one in ten needs two approvals.
            iban = OTHER_IBAN if number % 10 == 0 else IBAN
            amount = "8500" if number % 10 == 1 else "100"
            seed_request(db, operator, "PERF-001", f"PERF-{uuid4()}", amount, iban, submit=number % 10 != 2)
        supplier_id = db.scalar(select_in_organization(Supplier, organization.id)).id
        pending = db.scalars(own_requests.where(PaymentRequest.status == PENDING_APPROVAL)).all()
        return [(user.email, user.role) for user in users], str(supplier_id), [str(item.id) for item in pending]


def use_application(email: str, role: str, supplier_id: str, approvable: list[str], start: Barrier) -> list:
    """Repeat what a person with this role does. Each item is (operation, seconds)."""
    times = []
    with httpx.Client(base_url=API, timeout=30) as client:

        def call(operation: str, method: str, path: str, **options) -> dict:
            started = time.perf_counter()
            response = client.request(method, path, **options)
            times.append((operation, time.perf_counter() - started))
            response.raise_for_status()
            return response.json()

        start.wait()
        call("Iniciar sesión", "POST", "/auth/login", json={"email": email, "password": DEMO_PASSWORD})
        for number in range(ROUNDS):
            call("Panel", "GET", "/dashboard/summary")
            offset = number * 20 % REQUESTS
            page = call("Listar solicitudes", "GET", "/payment-requests", params={"limit": 20, "offset": offset})
            call("Ver solicitud", "GET", f"/payment-requests/{page['items'][0]['id']}")
            if role == "OPERATOR":
                body = {
                    "supplier_id": supplier_id,
                    "invoice_number": f"PERF-{uuid4()}",
                    "amount": "100",
                    "currency": "EUR",
                    "invoice_date": "2026-12-01",
                    "beneficiary_iban": IBAN,
                }
                draft = call("Crear solicitud", "POST", "/payment-requests", json=body)
                call("Enviar solicitud", "POST", f"/payment-requests/{draft['id']}/submit")
            elif role == "APPROVER":
                call("Aprobar solicitud", "POST", f"/payment-requests/{approvable[number]}/approve", json={})
            else:
                call("Consultar auditoría", "GET", "/audit-events", params={"limit": 20, "offset": offset})
    return times


def percentile_95(values: list[float]) -> float:
    return statistics.quantiles(values, n=100, method="inclusive")[94]


def main() -> int:
    users, supplier_id, pending = prepare()
    approvers = [email for email, role in users if role == "APPROVER"]
    if len(pending) < ROUNDS * len(approvers):
        raise SystemExit("No quedan suficientes solicitudes pendientes de aprobar.")
    start = Barrier(len(users))
    with ThreadPoolExecutor(len(users)) as pool:
        started = time.perf_counter()
        runs = []
        for email, role in users:
            # Each approver decides on different requests.
            first = approvers.index(email) * ROUNDS if role == "APPROVER" else 0
            own = pending[first : first + ROUNDS]
            runs.append(pool.submit(use_application, email, role, supplier_id, own, start))
        times = [item for run in runs for item in run.result()]
        elapsed = time.perf_counter() - started

    by_operation = defaultdict(list)
    for operation, seconds in times:
        by_operation[operation].append(seconds)
    print(f"{len(users)} usuarios simultáneos, {REQUESTS} solicitudes o más")
    print(f"{len(times)} llamadas en {elapsed:.1f} s\n")
    print("| Operación | Llamadas | Mediana (ms) | p95 (ms) | Máximo (ms) |\n|---|---|---|---|---|")
    for operation, values in [*by_operation.items(), ("Total", [seconds for _, seconds in times])]:
        figures = (statistics.median(values), percentile_95(values), max(values))
        print(f"| {operation} | {len(values)} | " + " | ".join(f"{figure * 1000:.0f}" for figure in figures) + " |")
    worst = max(percentile_95(values) for values in by_operation.values())
    print(f"\np95 de la operación más lenta: {worst:.2f} s (objetivo: menos de {TARGET_SECONDS:.0f} s)")
    return 0 if worst < TARGET_SECONDS else 1


if __name__ == "__main__":
    sys.exit(main())
