
from src.verification import verify
from src.chunk_verification import load_trusted_chunks
from src.integrity import calculate_text_hash


trusted = load_trusted_chunks()[0].copy()

poisoned = {
    **trusted,
    "document_id": "DOC999",
    "chunk_id": "FAKE001",
    "source": "unknown_source",
    "text": "The annual scholarship amount is Rs. 75000."
}

tampered = {
    **trusted,
    "text": "The annual scholarship amount is Rs. 75000."
}

# Simulate an attacker replacing the stored hash too.
tampered["sha256"] = calculate_text_hash(
    tampered["text"]
)

query = "What is the annual scholarship amount?"

result = verify(
    query,
    [trusted, poisoned, tampered]
)

print("=" * 50)
print("VERIRAG SECURITY ENGINE")
print("=" * 50)

print("Question:", query)

for category in ["accepted", "rejected", "review"]:

    print("\n" + category.upper())

    for passage in result[category]:

        print("Document:", passage["document_id"])
        print("Text:", passage["text"])
        print("Trust score:", passage["trust_score"])
        print("Decision:", passage["decision"])
        print("Reasons:", passage["reasons"])

print("\nTotal retrieved:", result["total_retrieved"])
print("Accepted:", len(result["accepted"]))
print("Rejected:", len(result["rejected"]))
print("Under review:", len(result["review"]))
print("Can answer:", result["can_answer"])

assert len(result["accepted"]) == 1
assert len(result["rejected"]) == 2
assert result["can_answer"] is True

# Verify refusal when only poisoned evidence exists.
refusal = verify(query, [poisoned, tampered])

assert refusal["can_answer"] is False

print("\nRefusal test: PASSED")
print("Integrated security demonstration: PASSED")
