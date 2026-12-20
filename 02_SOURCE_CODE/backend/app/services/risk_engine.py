"""Deterministic rules R01, R02 and R04. R03 (duplicates) is a unique index in the database.

Pure functions: no database, network or AI models, so the rules can be tested in isolation.
"""

from dataclasses import dataclass
from decimal import Decimal

ENGINE_VERSION = "1.0"
BLOCK = "BLOCK"
ALLOW = "ALLOW_TO_APPROVAL"


@dataclass(frozen=True)
class Assessment:
    risk_level: str
    decision: str
    findings: list[dict[str, str]]
    required_approvals: int


def assess(
    *,
    beneficiary_fingerprint: str,
    verified_fingerprint: str | None,
    amount: Decimal,
    threshold: Decimal,
    minimum_approvals: int = 1,
) -> Assessment:
    """The accounts are compared by the fingerprints of their IBANs, so the engine never sees them.

    `minimum_approvals` is what earlier assessments already required: raising the threshold cannot lower it.
    """
    findings = []
    if verified_fingerprint is None:
        findings.append(
            _finding(
                "R01",
                "UNVERIFIED_BANK_ACCOUNT",
                "BLOCKING",
                "El proveedor no tiene una cuenta verificada. Un aprobador debe verificarla antes de reevaluar.",
            )
        )
    elif beneficiary_fingerprint != verified_fingerprint:
        findings.append(
            _finding(
                "R02",
                "IBAN_MISMATCH",
                "BLOCKING",
                "El IBAN no coincide con la cuenta verificada del proveedor. Confírmalo por un canal conocido, "
                "nunca con los datos de la factura.",
            )
        )
    blocked = bool(findings)

    required_approvals = max(minimum_approvals, 2 if amount >= threshold else 1)
    if required_approvals == 2:
        findings.append(
            _finding(
                "R04",
                "HIGH_AMOUNT",
                "INFO",
                "El importe alcanza el umbral aplicado a la solicitud: se necesitan dos aprobaciones independientes.",
            )
        )
    return Assessment(
        risk_level="HIGH" if blocked else "LOW",
        decision=BLOCK if blocked else ALLOW,
        findings=findings,
        required_approvals=required_approvals,
    )


def _finding(rule: str, code: str, severity: str, description: str) -> dict[str, str]:
    return {"rule": rule, "code": code, "severity": severity, "description": description}
