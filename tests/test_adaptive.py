
from src.adaptive_retrieval import adaptive_retrieve
from src.chunk_verification import load_trusted_chunks
from src.refusal import generate_refusal
from src.integrity import calculate_text_hash


QUERY = "What is the annual scholarship amount?"


def get_trusted():
    return load_trusted_chunks()[0].copy()


def get_poisoned(number):

    passage = {
        **get_trusted(),
        "document_id": f"FAKE{number}",
        "chunk_id": f"POISON{number}",
        "source": "unknown_source",
        "text": (
            "The annual scholarship amount "
            "is Rs. 75000."
        )
    }

    passage["sha256"] = calculate_text_hash(
        passage["text"]
    )

    return passage


def test_clean_retrieval():

    def mock_retrieve(query, k):
        return [get_trusted()]

    result = adaptive_retrieve(
        QUERY, mock_retrieve
    )

    assert result["can_answer"] is True
    assert result["retrieval_rounds"] == 1
    assert len(result["accepted"]) == 1


def test_adaptive_recovery():

    dataset = [
        get_poisoned(1),
        get_poisoned(2),
        get_poisoned(3),
        get_trusted()
    ]

    def mock_retrieve(query, k):
        return dataset[:k]

    result = adaptive_retrieve(
        QUERY, mock_retrieve
    )

    assert result["can_answer"] is True
    assert result["retrieval_rounds"] == 2
    assert len(result["accepted"]) == 1
    assert len(result["rejected"]) == 3


def test_complete_poisoning():

    dataset = [
        get_poisoned(i)
        for i in range(10)
    ]

    def mock_retrieve(query, k):
        return dataset[:k]

    result = adaptive_retrieve(
        QUERY, mock_retrieve
    )

    assert result["can_answer"] is False
    assert result["status"] == "REFUSED"
    assert len(result["accepted"]) == 0

    refusal = generate_refusal(result)

    assert refusal["status"] == "REFUSED"
    assert refusal["citations"] == []
