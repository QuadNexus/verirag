
from src.semantic_verification import semantic_compare


examples = [
    {
        "name": "Scholarship amount",
        "trusted": "The scholarship is Rs. 25000.",
        "candidate": "The scholarship is Rs. 75000."
    },
    {
        "name": "Eligibility",
        "trusted": "Applicants must be at least 18 years old.",
        "candidate": "Applicants under 18 are eligible."
    },
    {
        "name": "Policy requirement",
        "trusted": "Identity verification is mandatory.",
        "candidate": "Identity verification is optional."
    },
    {
        "name": "Supporting evidence",
        "trusted": "The application deadline is June 30.",
        "candidate": "Applications close on June 30."
    },
    {
        "name": "Unrelated information",
        "trusted": "The scholarship is Rs. 25000.",
        "candidate": "The university has a library."
    }
]


for example in examples:

    print("\n" + "=" * 50)

    print("TEST:", example["name"])

    print("Trusted:", example["trusted"])

    print("Candidate:", example["candidate"])

    result = semantic_compare(
        example["trusted"],
        example["candidate"]
    )

    print("Result:", result)
