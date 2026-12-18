
from src.decision import make_security_decision


def test_verified_supported():
    result = make_security_decision(
        True, True, True, "SUPPORTED"
    )
    assert result["decision"] == "ACCEPT"


def test_verified_uncorroborated():
    result = make_security_decision(
        True, True, True, "UNKNOWN"
    )
    assert result["decision"] == "ACCEPT"


def test_untrusted_source():
    result = make_security_decision(
        False, True, True, "SUPPORTED"
    )
    assert result["decision"] == "REJECT"


def test_modified_document():
    result = make_security_decision(
        True, False, True, "SUPPORTED"
    )
    assert result["decision"] == "REJECT"


def test_modified_chunk():
    result = make_security_decision(
        True, True, False, "SUPPORTED"
    )
    assert result["decision"] == "REJECT"


def test_potential_contradiction():
    result = make_security_decision(
        True, True, True, "REVIEW"
    )
    assert result["decision"] == "REVIEW"


def test_invalid_status():
    result = make_security_decision(
        True, True, True, "INVALID"
    )
    assert result["decision"] == "REVIEW"
