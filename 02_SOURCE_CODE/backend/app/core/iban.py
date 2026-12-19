import re

IBAN_FORMAT = re.compile(r"[A-Z]{2}[0-9]{2}[A-Z0-9]{11,30}")
SPANISH_IBAN_FORMAT = re.compile(r"ES[0-9]{22}")


def normalize_iban(value: str) -> str:
    """Return the IBAN in upper case without spaces, or raise ValueError if its format is invalid.

    Only the format is checked. It does not prove that the account exists or who owns it.
    """
    iban = re.sub(r"\s", "", value).upper()
    expected_format = SPANISH_IBAN_FORMAT if iban.startswith("ES") else IBAN_FORMAT
    if not expected_format.fullmatch(iban):
        raise ValueError("El formato del IBAN no es válido.")
    return iban


def mask_iban(iban: str) -> str:
    masked = iban[:2] + "*" * (len(iban) - 6) + iban[-4:]
    return " ".join(masked[start : start + 4] for start in range(0, len(masked), 4))
