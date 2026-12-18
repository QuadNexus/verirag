from pathlib import Path

from src.security import load_manifest
from src.integrity import verify_file_integrity
from src.chunk_verification import verify_chunk, load_trusted_chunks
from src.schema import validate_passage
from src.consistency import assess_consistency
from src.decision import make_security_decision
from src.quarantine import quarantine_passage

ROOT = Path(__file__).resolve().parent.parent


def verify(query, passages):
    manifest = load_manifest()
    trusted_chunks = load_trusted_chunks()

    documents = {
        doc["document_id"]: doc
        for doc in manifest["documents"]
    }

    accepted = []
    rejected = []
    review = []
    document_cache = {}

    for passage in passages:
        validation = validate_passage(passage)

        if not validation["valid"]:
            rejected.append({
                "passage": passage,
                "decision": "REJECT",
                "trust_score": 0.0,
                "reasons": validation["errors"]
            })
            continue

        document_id = passage["document_id"]
        document = documents.get(document_id)

        source_verified = bool(
            document and document["source"] == passage["source"]
        )

        document_verified = False
        chunk_verified = False

        consistency = {
            "status": "UNKNOWN",
            "consistency_score": None,
            "reason": "Not assessed",
            "comparisons": []
        }

        if source_verified:
            if document_id not in document_cache:
                document_cache[document_id] = verify_file_integrity(
                    ROOT / document["path"],
                    document["sha256"]
                )

            document_verified = document_cache[document_id]

        if source_verified and document_verified:
            chunk_result = verify_chunk(passage)

            if isinstance(chunk_result, dict):
                chunk_verified = bool(
                    chunk_result.get("verified", False)
                )
            else:
                chunk_verified = chunk_result is True

        if source_verified and document_verified and chunk_verified:
            consistency = assess_consistency(
                passage,
                trusted_chunks
            )

        decision = make_security_decision(
            source_verified,
            document_verified,
            chunk_verified,
            consistency["status"]
        )

        evidence = {
            **passage,
            "source_verified": source_verified,
            "document_verified": document_verified,
            "chunk_verified": chunk_verified,
            "consistency_status": consistency["status"],
            "consistency_score": consistency["consistency_score"],
            "contradiction": (
                True if consistency["status"] == "REVIEW"
                else False if consistency["status"] == "SUPPORTED"
                else None
            ),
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
            quarantine_passage(
                passage,
                decision["reason"],
                decision["trust_score"],
                decision["decision"]
            )

            if decision["decision"] == "REJECT":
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
