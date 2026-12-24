from intel.config import normalize_phone


def test_T50_normalize_phone_strips_spaces():
    assert normalize_phone("+1 628 800 7728") == "+16288007728"
