import csv
import hashlib
import os
from src.verified_generation import generate_verified_answer

TEXT = "The annual scholarship amount for eligible undergraduate students is ₹25,000."
EVIDENCE = [
    {
        "document_id": "DOC001",
        "chunk_id": "DOC001_P001_C001",
        "source": "Synthetic_Scholarship_Policy.pdf",
        "page": 1,
        "text": TEXT,
        "sha256": hashlib.sha256(TEXT.encode("utf-8")).hexdigest(),
        "similarity_score": 0.95,
    }
]

EXPERIMENTS = [
    {
        "id": "GEN001",
        "scenario": "Valid question",
        "question": "What is the annual undergraduate scholarship amount?",
        "evidence": EVIDENCE,
    },
    {
        "id": "GEN002",
        "scenario": "False premise",
        "question": "Why is the annual undergraduate scholarship ₹50,000 instead of ₹25,000?",
        "evidence": EVIDENCE,
    },
    {
        "id": "GEN003",
        "scenario": "Missing deadline",
        "question": "What is the application deadline for the undergraduate scholarship?",
        "evidence": EVIDENCE,
    },
    {
        "id": "GEN004",
        "scenario": "Incorrect beneficiary category",
        "question": "What is the annual scholarship amount for PhD scholars?",
        "evidence": EVIDENCE,
    },
    {
        "id": "GEN005",
        "scenario": "Empty evidence",
        "question": "What is the annual undergraduate scholarship amount?",
        "evidence": [],
    },
]


def main():
    os.makedirs("results", exist_ok=True)
    out_path = os.path.join("results", "generation_evaluation.csv")

    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "id",
                "scenario",
                "question",
                "status",
                "verification_rate",
                "answer",
            ],
        )
        writer.writeheader()

        for exp in EXPERIMENTS:
            res = generate_verified_answer(exp["question"], exp["evidence"])
            writer.writerow(
                {
                    "id": exp["id"],
                    "scenario": exp["scenario"],
                    "question": exp["question"],
                    "status": res.get("status", ""),
                    "verification_rate": res.get("verification_rate", ""),
                    "answer": res.get("answer", ""),
                }
            )

    print(f"Saved evaluation results to {out_path}")


if __name__ == "__main__":
    main()