
from src.answer_verification import verify_claims


EVIDENCE = [
    {
        "document_id": "DOC001",
        "chunk_id": "DOC001_P001_C001",
        "source": "Synthetic_Policy.pdf",
        "page": 1,
        "text": "The annual scholarship is ₹25,000."
    }
]


def test_valid_claim():

    claims = [{
        "claim": "The scholarship is ₹25,000.",
        "chunk_id": "DOC001_P001_C001",
        "quote": "The annual scholarship is ₹25,000."
    }]

    result = verify_claims(
        claims,
        EVIDENCE,
        semantic_checker=lambda claim, text: True
    )

    assert result["can_answer"] is True
    assert result["verification_rate"] == 100


def test_invalid_citation():

    claims = [{
        "claim": "The scholarship is ₹25,000.",
        "chunk_id": "FAKE_CHUNK",
        "quote": "The annual scholarship is ₹25,000."
    }]

    result = verify_claims(
        claims,
        EVIDENCE,
        semantic_checker=lambda claim, text: True
    )

    assert result["can_answer"] is False
    assert result["rejected_claims"][0]["reason"] == (
        "Invalid citation ID"
    )


def test_fabricated_quote():

    claims = [{
        "claim": "The scholarship is ₹75,000.",
        "chunk_id": "DOC001_P001_C001",
        "quote": "The annual scholarship is ₹75,000."
    }]

    result = verify_claims(
        claims,
        EVIDENCE,
        semantic_checker=lambda claim, text: True
    )

    assert result["can_answer"] is False


def test_unsupported_claim():

    claims = [{
        "claim": "The scholarship is ₹75,000.",
        "chunk_id": "DOC001_P001_C001",
        "quote": "The annual scholarship is ₹25,000."
    }]

    result = verify_claims(
        claims,
        EVIDENCE,
        semantic_checker=lambda claim, text: False
    )

    assert result["can_answer"] is False
    assert result["verification_rate"] == 0


def test_empty_claims():

    result = verify_claims([], EVIDENCE)

    assert result["can_answer"] is False


def test_missing_semantic_verifier():

    claims = [{
        "claim": "The scholarship is ₹25,000.",
        "chunk_id": "DOC001_P001_C001",
        "quote": "The annual scholarship is ₹25,000."
    }]

    result = verify_claims(claims, EVIDENCE)

    assert result["can_answer"] is False


def test_semantic_verifier_failure():

    def failing_checker(claim, text):
        raise RuntimeError("API unavailable")

    claims = [{
        "claim": "The scholarship is ₹25,000.",
        "chunk_id": "DOC001_P001_C001",
        "quote": "The annual scholarship is ₹25,000."
    }]

    result = verify_claims(
        claims,
        EVIDENCE,
        semantic_checker=failing_checker
    )

    assert result["can_answer"] is False
