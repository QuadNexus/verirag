
from src.claim_alignment import find_related_evidence


trusted_passages = [
    {
        "chunk_id": "CHUNK001",
        "text": "The annual scholarship amount is Rs. 25000."
    },
    {
        "chunk_id": "CHUNK002",
        "text": "The university library opens at 9 AM."
    },
    {
        "chunk_id": "CHUNK003",
        "text": "Students must carry identity cards."
    },
    {
        "chunk_id": "CHUNK004",
        "text": "Applicants must be at least 18 years old."
    }
]


candidates = [
    "The annual scholarship amount is Rs. 75000.",
    "Applicants under 18 years old are eligible.",
    "The university library opens at 11 AM."
]


for candidate in candidates:

    print("\n" + "=" * 50)
    print("Candidate:", candidate)

    matches = find_related_evidence(
        candidate,
        trusted_passages
    )

    if not matches:
        print("No related evidence found.")

    for match in matches:
        print("Matched chunk:", match["chunk_id"])
        print("Trusted text:", match["text"])
        print("Similarity:", match["alignment_score"])
