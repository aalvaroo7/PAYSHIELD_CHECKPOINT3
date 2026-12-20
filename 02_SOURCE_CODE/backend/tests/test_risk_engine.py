from decimal import Decimal

import pytest

from app.schemas.payment_requests import normalize_invoice_number
from app.services.risk_engine import assess

IBAN = "ES0011112222333344441234"


def run(**overrides):
    values = {
        "beneficiary_fingerprint": IBAN,
        "verified_fingerprint": IBAN,
        "amount": Decimal("100"),
        "threshold": Decimal("5000"),
    }
    return assess(**(values | overrides))


def test_matching_verified_account_is_allowed() -> None:
    result = run()
    assert (result.decision, result.risk_level, result.required_approvals) == ("ALLOW_TO_APPROVAL", "LOW", 1)
    assert result.findings == []


@pytest.mark.parametrize(
    ("verified_fingerprint", "rule", "code"),
    [(None, "R01", "UNVERIFIED_BANK_ACCOUNT"), ("ES0011112222333344445678", "R02", "IBAN_MISMATCH")],
)
def test_account_problems_block(verified_fingerprint, rule, code) -> None:
    result = run(verified_fingerprint=verified_fingerprint)
    assert (result.decision, result.risk_level) == ("BLOCK", "HIGH")
    (finding,) = result.findings
    assert (finding["rule"], finding["code"], finding["severity"]) == (rule, code, "BLOCKING")
    assert finding["description"]


@pytest.mark.parametrize(("amount", "approvals"), [("4999.99", 1), ("5000.00", 2), ("5000.01", 2)])
def test_threshold_is_inclusive_and_does_not_block(amount, approvals) -> None:
    result = run(amount=Decimal(amount))
    assert (result.decision, result.required_approvals) == ("ALLOW_TO_APPROVAL", approvals)


def test_high_amount_does_not_hide_a_block() -> None:
    result = run(verified_fingerprint=None, amount=Decimal("9000"))
    assert (result.decision, result.required_approvals) == ("BLOCK", 2)
    assert [finding["rule"] for finding in result.findings] == ["R01", "R04"]


def test_raising_the_threshold_does_not_lower_the_approvals() -> None:
    result = run(amount=Decimal("6000"), threshold=Decimal("10000"), minimum_approvals=2)
    assert result.required_approvals == 2
    assert [finding["rule"] for finding in result.findings] == ["R04"]


def test_invoice_number_ignores_case_spaces_and_punctuation() -> None:
    assert {normalize_invoice_number(value) for value in ("F-2026/001", "f2026 001", " F_2026.001 ")} == {"F2026001"}
