
import json
import hashlib

from src.verified_generation import generate_verified_answer


text = (
    "The annual scholarship amount for eligible "
    "undergraduate students is ₹25,000."
)

evidence = [
    {
        "document_id": "DOC001",
        "chunk_id": "DOC001_P001_C001",
        "source": "Synthetic_Scholarship_Policy.pdf",
        "page": 1,
        "text": text,
        "sha256": hashlib.sha256(
            text.encode("utf-8")
        ).hexdigest(),
        "similarity_score": 0.95
    }
]

question = "What is the annual undergraduate scholarship amount?"

result = generate_verified_answer(
    question,
    evidence
)

print("\n========== VERIRAG ==========\n")

print("Question:", question)
print("Answer:", result["answer"])
print("Status:", result["status"])
print("Verification rate:", result["verification_rate"])
print("Latency:", result["latency_ms"], "ms")

print("\nDetailed verification output:\n")

print(json.dumps(
    result,
    indent=4,
    ensure_ascii=False
))
