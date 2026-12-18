import pytest

from app.core.iban import mask_iban, normalize_iban


def test_normalize_removes_spaces_and_uppercases() -> None:
    assert normalize_iban(" es00 0000 0000 0000 0000 1234 ") == "ES0000000000000000001234"


@pytest.mark.parametrize("value", ["", "1234", "ES00", "ES00000000000000000012345", "ES00-0000-0000-0000-0000-1234"])
def test_normalize_rejects_invalid_format(value: str) -> None:
    with pytest.raises(ValueError):
        normalize_iban(value)


def test_mask_only_shows_country_and_last_four() -> None:
    assert mask_iban("ES0012345678901234561234") == "ES** **** **** **** **** 1234"
