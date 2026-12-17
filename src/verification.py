
from src.security import (
    load_manifest,
    verify_document,
    ROOT
)
from src.chunk_verification import (
    verify_chunk,
    load_trusted_chunks
)
from src.trust import calculate_trust_score
from src.contradiction import detect_contradiction
from src.quarantine import quarantine_passage


def verify(query, passages):

    accepted = []
    rejected = []
    review = []

    manifest = load_manifest()

    documents = {
        doc["document_id"]: doc
        for doc in manifest["documents"]
    }

    trusted_chunks = load_trusted_chunks()

    for passage in passages:

        doc = documents.get(
            passage.get("document_id")
        )

        source_ok = bool(
            doc and
            doc["source"] == passage.get("source")
        )

        document_ok = False

        if source_ok:

            result = verify_document(
                passage["document_id"],
                passage["source"],
                ROOT / doc["path"]
            )

            document_ok = result["verified"]

        chunk_ok = verify_chunk(passage)

        consistency = None
        contradiction = None

        # Prototype: compare the same scholarship claim.
        claim = "annual scholarship amount"

        text = passage.get("text", "")

        if (
            isinstance(text, str)
            and "scholarship" in query.lower()
            and claim in text.lower()
        ):

            comparisons = []

            for trusted in trusted_chunks:

                if claim not in trusted["text"].lower():
                    continue

                comparison = detect_contradiction(
                    trusted["text"],
                    text,
                    same_claim=True
                )

                comparisons.append(comparison)

            scores = [
                c["consistency_score"]
                for c in comparisons
                if c["consistency_score"] is not None
            ]

            if scores:
                consistency = min(scores)
                contradiction = consistency == 0.0

        # Unknown consistency must not auto-pass.
        score = calculate_trust_score(
            source_ok,
            document_ok,
            chunk_ok,
            consistency if consistency is not None else 0.0
        )

        reasons = []

        if not source_ok:
            reasons.append("Unapproved source or document")

        if not document_ok:
            reasons.append("Document integrity not verified")

        if not chunk_ok:
            reasons.append("Canonical chunk verification failed")

        if contradiction:
            reasons.append("Conflicting factual information")

        if consistency is None:
            reasons.append("Consistency not established")

        decision = score["decision"]

        evidence = {
            **passage,
            "source_verified": source_ok,
            "document_verified": document_ok,
            "chunk_verified": chunk_ok,
            "contradiction": contradiction,
            "consistency_score": consistency,
            "trust_score": score["trust_score"],
            "decision": decision,
            "reasons": reasons
        }

        if decision == "ACCEPT":

            accepted.append(evidence)

        else:

            quarantine_passage(
                passage,
                reason="; ".join(reasons)
                or "Additional verification required",
                trust_score=score["trust_score"],
                decision=decision
            )

            if decision == "REJECT":
                rejected.append(evidence)
            else:
                review.append(evidence)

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
