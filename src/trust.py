
def calculate_trust_score(
    source_verified,
    document_verified,
    passage_verified,
    consistency_score
):
    """Calculate evidence trust and security decision."""

    if not 0 <= consistency_score <= 1:
        raise ValueError("Consistency must be between 0 and 1")

    score = (
        0.30 * int(source_verified)
        + 0.30 * int(document_verified)
        + 0.25 * int(passage_verified)
        + 0.15 * consistency_score
    )

    # Mandatory security checks
    if not all([
        source_verified,
        document_verified,
        passage_verified
    ]):
        decision = "REJECT"

    elif consistency_score < 0.8:
        decision = "REVIEW"

    elif score >= 0.80:
        decision = "ACCEPT"

    else:
        decision = "REVIEW"

    return {
        "trust_score": round(score, 2),
        "decision": decision
    }


if __name__ == "__main__":

    print("Trusted evidence:")
    print(calculate_trust_score(True, True, True, 1.0))

    print("\nPoisoned evidence:")
    print(calculate_trust_score(False, False, False, 0.0))

    print("\nModified passage:")
    print(calculate_trust_score(True, True, False, 1.0))

    print("\nConflicting evidence:")
    print(calculate_trust_score(True, True, True, 0.0))
