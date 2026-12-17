from src.llm import generate_answer

question = "What is the annual scholarship amount?"

# Synthetic test evidence
evidence = [
    {
        "chunk_id": "chunk_001",
        "document_id": "policy_001",
        "title": "Scholarship Policy",
        "page": 12,
        "text": "The annual scholarship amount is ₹25,000."
    },
    {
        "chunk_id": "chunk_002",
        "document_id": "handbook_001",
        "title": "Student Handbook",
        "page": 18,
        "text": "Eligible students receive ₹25,000 annually."
    }
]

answer = generate_answer(question, evidence)

print("\nQuestion:", question)
print("\nAnswer:", answer)