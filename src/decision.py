
def make_security_decision(
    source_verified,
    document_verified,
    chunk_verified,
    consistency_status
):
    checks = {
        "source": source_verified,
        "document": document_verified,
        "chunk": chunk_verified
    }

    failed_checks = [
        name
        for name, passed in checks.items()
        if not passed
    ]

    if failed_checks:
        return {
            "decision": "REJECT",
            "trust_score": 0.0,
            "reason": (
                "Failed checks: "
                + ", ".join(failed_checks)
            )
        }

    if consistency_status == "REVIEW":
        return {
            "decision": "REVIEW",
            "trust_score": 0.85,
            "reason": "Potential semantic contradiction"
        }

    if consistency_status == "SUPPORTED":
        return {
            "decision": "ACCEPT",
            "trust_score": 1.0,
            "reason": "Verified and corroborated evidence"
        }

    if consistency_status == "UNKNOWN":
        return {
            "decision": "ACCEPT",
            "trust_score": 0.85,
            "reason": "Integrity verified; not corroborated"
        }

    return {
        "decision": "REVIEW",
        "trust_score": 0.85,
        "reason": "Unrecognized consistency status"
    }
