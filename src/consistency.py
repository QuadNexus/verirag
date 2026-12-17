
from src.claim_alignment import find_related_evidence
from src.semantic_verification import semantic_compare


def assess_consistency(
    candidate,
    trusted_passages
):
    # Exclude the candidate's own canonical chunk.
    references = [
        passage
        for passage in trusted_passages
        if (
            passage["document_id"],
            passage["chunk_id"]
        ) != (
            candidate["document_id"],
            candidate["chunk_id"]
        )
    ]

    matches = find_related_evidence(
        candidate["text"],
        references
    )

    comparisons = []

    for match in matches:

        result = semantic_compare(
            match["text"],
            candidate["text"]
        )

        comparisons.append({
            "reference_document": match["document_id"],
            "reference_chunk": match["chunk_id"],
            "alignment_score": match["alignment_score"],
            "label": result["label"],
            "confidence": result["confidence"],
            "contradiction": result["contradiction"]
        })

    potential_conflict = any(
        item["contradiction"] is True
        for item in comparisons
    )

    supporting_evidence = any(
        item["label"] == "entailment"
        and item["contradiction"] is False
        for item in comparisons
    )

    if potential_conflict:
        return {
            "status": "REVIEW",
            "consistency_score": None,
            "reason": "Potential conflicting evidence",
            "comparisons": comparisons
        }

    if supporting_evidence:
        return {
            "status": "SUPPORTED",
            "consistency_score": 1.0,
            "reason": "Supporting evidence found",
            "comparisons": comparisons
        }

    return {
        "status": "UNKNOWN",
        "consistency_score": None,
        "reason": "Independent corroboration unavailable",
        "comparisons": comparisons
    }
