
import re
from decimal import Decimal


def extract_amounts(text):
    """Extract monetary values from a passage."""

    pattern = (
        r"(?:Rs\.?|INR|\u20b9)\s*"
        r"(\d[\d,]*(?:\.\d+)?)"
    )

    matches = re.findall(pattern, text, re.IGNORECASE)

    return [
        Decimal(value.replace(",", ""))
        for value in matches
    ]


def detect_contradiction(
    trusted_text,
    candidate_text,
    same_claim=False
):
    """Compare monetary values for the same claim."""

    trusted_values = extract_amounts(trusted_text)
    candidate_values = extract_amounts(candidate_text)

    result = {
        "contradiction": None,
        "consistency_score": None,
        "reason": "Insufficient comparable evidence"
    }

    # Only compare passages about the same claim.
    if not same_claim:
        return result

    # Avoid comparing ambiguous multiple amounts.
    if len(trusted_values) != 1:
        return result

    if len(candidate_values) != 1:
        return result

    if trusted_values[0] != candidate_values[0]:
        return {
            "contradiction": True,
            "consistency_score": 0.0,
            "reason": (
                f"Conflicting amounts: "
                f"{trusted_values[0]} vs "
                f"{candidate_values[0]}"
            )
        }

    return {
        "contradiction": False,
        "consistency_score": 1.0,
        "reason": "Monetary values are consistent"
    }


if __name__ == "__main__":

    trusted = (
        "The annual scholarship amount is Rs. 25000."
    )

    poisoned = (
        "The annual scholarship amount is Rs. 75000."
    )

    supporting = (
        "The annual scholarship amount is INR 25,000."
    )

    print("TEST 1: Poisoned evidence")
    print(detect_contradiction(
        trusted, poisoned, same_claim=True
    ))

    print("\nTEST 2: Supporting evidence")
    print(detect_contradiction(
        trusted, supporting, same_claim=True
    ))

    print("\nTEST 3: Unrelated evidence")
    print(detect_contradiction(
        trusted,
        "The tuition fee is Rs. 50000."
    ))
