
from src.integrity import (
    calculate_text_hash,
    calculate_file_hash,
    verify_text_integrity,
    verify_file_integrity
)

from src.trust import calculate_trust_score

from src.contradiction import detect_contradiction

from src.quarantine import (
    quarantine_passage,
    load_quarantine_log,
    get_quarantine_summary
)


def test_original_passage():

    text = "Scholarship amount is Rs. 25000."
    trusted_hash = calculate_text_hash(text)

    assert verify_text_integrity(
        text, trusted_hash
    ) is True


def test_poisoned_passage():

    original = "Scholarship amount is Rs. 25000."
    poisoned = "Scholarship amount is Rs. 75000."

    trusted_hash = calculate_text_hash(original)

    assert verify_text_integrity(
        poisoned, trusted_hash
    ) is False


def test_modified_file(tmp_path):

    document = tmp_path / "policy.txt"
    document.write_text("Original policy")

    trusted_hash = calculate_file_hash(document)

    assert verify_file_integrity(
        document, trusted_hash
    ) is True

    document.write_text("Modified policy")

    assert verify_file_integrity(
        document, trusted_hash
    ) is False


def test_missing_file(tmp_path):

    assert verify_file_integrity(
        tmp_path / "missing.txt", "invalid_hash"
    ) is False


def test_trusted_evidence():

    result = calculate_trust_score(
        True, True, True, 1.0
    )

    assert result["trust_score"] == 1.0
    assert result["decision"] == "ACCEPT"


def test_untrusted_source():

    result = calculate_trust_score(
        False, True, True, 1.0
    )

    assert result["decision"] == "REJECT"


def test_modified_document():

    result = calculate_trust_score(
        True, False, True, 1.0
    )

    assert result["decision"] == "REJECT"


def test_modified_chunk():

    result = calculate_trust_score(
        True, True, False, 1.0
    )

    assert result["decision"] == "REJECT"


def test_conflicting_evidence():

    result = calculate_trust_score(
        True, True, True, 0.0
    )

    assert result["decision"] == "REVIEW"


def test_contradiction():

    result = detect_contradiction(
        "Scholarship is Rs. 25000.",
        "Scholarship is Rs. 75000.",
        same_claim=True
    )

    assert result["contradiction"] is True


def test_consistent_evidence():

    result = detect_contradiction(
        "Scholarship is Rs. 25000.",
        "Scholarship is INR 25,000.",
        same_claim=True
    )

    assert result["contradiction"] is False


def test_unrelated_evidence():

    result = detect_contradiction(
        "Scholarship is Rs. 25000.",
        "Tuition fee is Rs. 50000."
    )

    assert result["contradiction"] is None


def test_quarantine(tmp_path):

    log_path = tmp_path / "quarantine.json"

    passage = {
        "document_id": "DOC999",
        "chunk_id": "CHUNK001",
        "source": "unknown_source",
        "page": 1
    }

    quarantine_passage(
        passage,
        reason="Untrusted source",
        trust_score=0.0,
        log_path=log_path
    )

    records = load_quarantine_log(log_path)
    summary = get_quarantine_summary(log_path)

    assert len(records) == 1
    assert records[0]["decision"] == "REJECT"
    assert summary["total_events"] == 1
    assert summary["rejected"] == 1
