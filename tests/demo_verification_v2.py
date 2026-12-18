from src.verification_v2 import verify
from src.chunk_verification import load_trusted_chunks
from src.integrity import calculate_text_hash


trusted = load_trusted_chunks()[0]

original = {
    **trusted,
    "sha256": calculate_text_hash(trusted["text"])
}

poisoned_text = "The annual scholarship amount is Rs. 75000."

tampered = {
    **original,
    "text": poisoned_text,
    "sha256": calculate_text_hash(poisoned_text)
}

untrusted = {
    **tampered,
    "document_id": "DOC999",
    "chunk_id": "DOC999_CHUNK001",
    "source": "unknown_source"
}

result = verify(
    "What is the annual scholarship amount?",
    [original, tampered, untrusted]
)

print("\n===== VERIRAG SECURITY DEMO =====")
print("Total retrieved:", result["total_retrieved"])
print("Accepted:", len(result["accepted"]))
print("Rejected:", len(result["rejected"]))
print("Under review:", len(result["review"]))
print("Can answer:", result["can_answer"])

for passage in result["accepted"]:
    print("\nACCEPTED:", passage["text"])

for passage in result["rejected"]:
    print("\nREJECTED:", passage.get("text"))
    print("Reasons:", passage["reasons"])

assert len(result["accepted"]) == 1
assert len(result["rejected"]) == 2

print("\nTesting fully poisoned retrieval...")

result = verify(
    "What is the annual scholarship amount?",
    [tampered, untrusted]
)

assert result["can_answer"] is False

print("Can answer:", result["can_answer"])
print("Refusal reason:", result["refusal_reason"])

print("\nALL DEMONSTRATION ASSERTIONS PASSED")
