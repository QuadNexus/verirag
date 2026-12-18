from src.pdf_verification import verify_pdf_passage
from src.pdf_registry import load_pdf_registry
from src.consistency import assess_consistency
from src.decision import make_security_decision
from src.quarantine import quarantine_passage


def verify(query, passages):
    documents, chunks = load_pdf_registry()

    accepted = []
    rejected = []
    review = []

    for passage in passages:
        integrity = verify_pdf_passage(passage)

        if not integrity["verified"]:
            evidence = {
                **passage,
                "decision": "REJECT",
                "trust_score": 0.0,
                "reasons": [integrity["reason"]]
            }

            rejected.append(evidence)

            if all(
                field in passage
                for field in (
                    "document_id", "chunk_id",
                    "source", "page"
                )
            ):
                quarantine_passage(
                    passage,
                    integrity["reason"],
                    0.0,
                    "REJECT"
                )

            continue

        consistency = assess_consistency(
            passage,
            list(chunks.values())
        )

        decision = make_security_decision(
            True,
            True,
            True,
            consistency["status"]
        )

        evidence = {
            **passage,
            "source_verified": True,
            "document_verified": True,
            "chunk_verified": True,
            "consistency_status": consistency["status"],
            "consistency_score": consistency["consistency_score"],
            "comparisons": consistency["comparisons"],
            "trust_score": decision["trust_score"],
            "decision": decision["decision"],
            "reasons": [
                decision["reason"],
                consistency["reason"]
            ]
        }

        if decision["decision"] == "ACCEPT":
            accepted.append(evidence)
        else:
            review.append(evidence)

            quarantine_passage(
                passage,
                decision["reason"],
                decision["trust_score"],
                decision["decision"]
            )

    return {
        "query": query,
        "accepted": accepted,
        "rejected": rejected,
        "review": review,
        "total_retrieved": len(passages),
        "can_answer": bool(accepted),
        "refusal_reason": (
            None if accepted
            else "Insufficient verified evidence"
        )
    }
