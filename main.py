from src.rag import conventional_rag


query = input("Enter your question: ")

result = conventional_rag(query)


print("\n========== CONVENTIONAL RAG ==========")

print("\nQuestion:", result["question"])

print("\nAnswer:")
print(result["answer"])


print("\n========== RETRIEVED EVIDENCE ==========")

for doc in result["retrieved_evidence"]:

    print("\nDocument ID:", doc["document_id"])
    print("Source:", doc["source"])
    print("Page:", doc["page"])
    print("Chunk ID:", doc["chunk_id"])
    print("Text:", doc["text"])
    print("SHA-256:", doc["sha256"])

    print(
        "Similarity:",
        round(doc["similarity_score"], 3)
    )


print("\n========== PERFORMANCE ==========")

print("Latency:", result["latency_ms"], "ms")
print("Retrieval attempts:", result["retrieval_attempts"])
print("Status:", result["status"])