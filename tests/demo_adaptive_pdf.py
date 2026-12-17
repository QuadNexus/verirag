import json
from src.adaptive_retrieval import adaptive_retrieve
from src.pdf_security_pipeline import verify

with open("data/processed/chunks.json", encoding="utf-8") as f:
    chunks = json.load(f)

def retrieve(query, k):
    return chunks[:k]

result = adaptive_retrieve(
    "What are the scholarship eligibility criteria?",
    retrieve_fn=retrieve,
    verify_fn=verify
)

print("Status:", result["status"])
print("Rounds:", result["retrieval_rounds"])
print("Accepted:", len(result["accepted"]))
print("Rejected:", len(result["rejected"]))
print("Can answer:", result["can_answer"])

assert result["status"] == "REFUSED"
assert result["can_answer"] is False
assert len(result["accepted"]) == 0

print("ADAPTIVE PDF TEST PASSED")
