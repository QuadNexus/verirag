import json
from src.pdf_security_pipeline import verify

with open("data/processed/chunks.json", encoding="utf-8") as file:
    chunks = json.load(file)

result = verify(
    "What are the scholarship eligibility criteria?",
    chunks[:3]
)

print("\n===== PDF SECURITY PIPELINE =====")
print("Retrieved:", result["total_retrieved"])
print("Accepted:", len(result["accepted"]))
print("Rejected:", len(result["rejected"]))
print("Review:", len(result["review"]))
print("Can answer:", result["can_answer"])

for passage in result["rejected"]:
    print(passage["chunk_id"], passage["reasons"])

assert len(result["rejected"]) == 3
assert result["can_answer"] is False

print("\nALL TESTS PASSED")
