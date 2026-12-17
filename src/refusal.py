
def generate_refusal(result):
    """Return a safe response when evidence is insufficient."""

    return {
        "answer": (
            "I cannot provide a reliable answer "
            "because insufficient verified evidence "
            "is available in the knowledge base."
        ),
        "status": "REFUSED",
        "reason": result.get(
            "refusal_reason"
        ) or "Insufficient verified evidence",
        "citations": [],
        "verified_count": len(
            result.get("accepted", [])
        ),
        "rejected_count": len(
            result.get("rejected", [])
        ),
        "review_count": len(
            result.get("review", [])
        ),
        "retrieval_rounds": result.get(
            "retrieval_rounds", 0
        )
    }
