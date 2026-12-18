
from src.hybrid_contradiction import hybrid_detect


examples = [
    (
        "Monetary poisoning",
        "The scholarship is Rs. 25000.",
        "The scholarship is Rs. 75000.",
        True
    ),
    (
        "Eligibility poisoning",
        "Applicants must be at least 18 years old.",
        "Applicants under 18 are eligible.",
        True
    ),
    (
        "Policy poisoning",
        "Identity verification is mandatory.",
        "Identity verification is optional.",
        True
    ),
    (
        "Identical evidence",
        "Applications close on June 30.",
        "Applications close on June 30.",
        True
    ),
    (
        "Unrelated evidence",
        "The scholarship is Rs. 25000.",
        "The university has a library.",
        False
    )
]


for name, trusted, candidate, same_claim in examples:

    print("\n" + "=" * 50)
    print("TEST:", name)
    print("Trusted:", trusted)
    print("Candidate:", candidate)

    result = hybrid_detect(
        trusted,
        candidate,
        same_claim=same_claim
    )

    for key, value in result.items():
        print(f"{key}: {value}")
