
import re


def normalize(text):
    return re.sub(r"\s+", " ", text).strip()


def verify_claims(claims, evidence, semantic_checker=None):
    """
    Verify each generated claim against its cited evidence.
    """

    evidence_map = {
        item["chunk_id"]: item
        for item in evidence
    }

    verified = []
    rejected = []

    for claim in claims:

        statement = claim.get("claim", "").strip()
        chunk_id = claim.get("chunk_id", "")
        quote = claim.get("quote", "").strip()

        # Check 1: Required fields
        if not statement or not chunk_id or not quote:
            rejected.append({
                **claim,
                "reason": "Missing claim or citation information"
            })
            continue

        # Check 2: Citation actually exists
        if chunk_id not in evidence_map:
            rejected.append({
                **claim,
                "reason": "Invalid citation ID"
            })
            continue

        source = evidence_map[chunk_id]

        # Check 3: Quoted evidence actually exists
        if normalize(quote) not in normalize(source["text"]):
            rejected.append({
                **claim,
                "reason": "Quoted evidence not found in source"
            })
            continue

        # Check 4: Does the evidence support the claim?
        if semantic_checker is None:
            rejected.append({
                **claim,
                "reason": "Semantic verification unavailable"
            })
            continue

        try:
            supported = semantic_checker(
                statement,
                source["text"]
            )
        except Exception:
            rejected.append({
                **claim,
                "reason": "Semantic verification failed"
            })
            continue

        if supported is not True:
            rejected.append({
                **claim,
                "reason": "Evidence does not support the claim"
            })
            continue

        verified.append({
            "claim": statement,
            "chunk_id": chunk_id,
            "document_id": source["document_id"],
            "source": source["source"],
            "page": source["page"],
            "quote": quote,
            "status": "verified"
        })

    total = len(claims)

    return {
        "verified_claims": verified,
        "rejected_claims": rejected,
        "total_claims": total,
        "verification_rate": (
            len(verified) / total * 100
            if total else 0
        ),
        "can_answer": (
            total > 0 and len(rejected) == 0
        )
    }
