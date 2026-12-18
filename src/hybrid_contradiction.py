
from src.contradiction import detect_contradiction
from src.semantic_verification import semantic_compare


def hybrid_detect(
    trusted_text,
    candidate_text,
    same_claim=False
):
    # Do not compare unrelated claims.
    if not same_claim:
        return {
            "contradiction": None,
            "consistency_score": None,
            "method": "none",
            "reason": "Claim alignment not established"
        }

    # Identical passages are consistent.
    if trusted_text.strip() == candidate_text.strip():
        return {
            "contradiction": False,
            "consistency_score": 1.0,
            "method": "exact_match",
            "reason": "Identical evidence"
        }

    # Stage 1: Rule-based verification.
    rule_result = detect_contradiction(
        trusted_text,
        candidate_text,
        same_claim=True
    )

    if rule_result.get("contradiction") is True:
        return {
            "contradiction": True,
            "consistency_score": 0.0,
            "method": "rule_based",
            "reason": "Conflicting monetary values"
        }

    # Stage 2: Semantic verification.
    semantic_result = semantic_compare(
        trusted_text,
        candidate_text
    )

    return {
        "contradiction": semantic_result.get(
            "contradiction"
        ),
        "consistency_score": semantic_result.get(
            "consistency_score"
        ),
        "method": "semantic_nli",
        "confidence": semantic_result.get(
            "confidence"
        ),
        "reason": semantic_result.get(
            "label", "unknown"
        )
    }
