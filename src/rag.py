import time
import hashlib

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.llm import generate_answer


# Temporary synthetic knowledge base
# Used only until Maitreyee's retrieval module is ready

TEMP_DOCUMENTS = [
    {
        "document_id": "policy_001",
        "source": "Scholarship Policy",
        "title": "Scholarship Policy",
        "page": 12,
        "chunk_id": "chunk_001",
        "text": "The annual scholarship amount is ₹25,000.",
        "synthetic": True
    },
    {
        "document_id": "handbook_001",
        "source": "Student Handbook",
        "title": "Student Handbook",
        "page": 18,
        "chunk_id": "chunk_002",
        "text": "Eligible students receive an annual scholarship of ₹25,000.",
        "synthetic": True
    },
    {
        "document_id": "academic_001",
        "source": "Academic Regulations",
        "title": "Academic Regulations",
        "page": 25,
        "chunk_id": "chunk_003",
        "text": "Students must maintain a minimum attendance of 75 percent.",
        "synthetic": True
    },
    {
        "document_id": "admission_001",
        "source": "Admission Handbook",
        "title": "Admission Handbook",
        "page": 8,
        "chunk_id": "chunk_004",
        "text": "The admission application deadline is June 30.",
        "synthetic": True
    }
]


# Create fingerprints for the original synthetic test fixtures.
# These are temporary chunk-text fingerprints.
# They are NOT a replacement for Keerthi's trusted manifest.

for document in TEMP_DOCUMENTS:

    document["sha256"] = hashlib.sha256(
        document["text"].encode("utf-8")
    ).hexdigest()


# Retrieval function compatible with adaptive retrieval
def retrieve(query, k=5):

    if not TEMP_DOCUMENTS:
        return []

    texts = [doc["text"] for doc in TEMP_DOCUMENTS]

    vectorizer = TfidfVectorizer()

    document_vectors = vectorizer.fit_transform(texts)

    query_vector = vectorizer.transform([query])

    scores = cosine_similarity(
        query_vector,
        document_vectors
    )[0]

    ranked_indices = scores.argsort()[::-1][:k]

    retrieved = []

    for index in ranked_indices:

        if scores[index] > 0:

            document = TEMP_DOCUMENTS[index].copy()

            document["similarity_score"] = float(
                scores[index]
            )

            retrieved.append(document)

    return retrieved


# Conventional RAG pipeline
def conventional_rag(query, k=5, retrieve_fn=None):

    start_time = time.perf_counter()

    # Allows integration with Maitreyee's retrieval later
    if retrieve_fn is None:
        retrieve_fn = retrieve

    # Step 1: Retrieve relevant passages
    evidence = retrieve_fn(query, k)

    # Step 2: Generate answer without VeriRAG security
    if not evidence:

        answer = "Insufficient relevant evidence."
        status = "refused"

    else:

        answer = generate_answer(query, evidence)
        status = "generated"

    # Step 3: Calculate response latency
    latency = (
        time.perf_counter() - start_time
    ) * 1000

    # Step 4: Return common structured response
    return {
        "mode": "conventional_rag",
        "question": query,
        "answer": answer,
        "citations": [],
        "retrieved_evidence": evidence,
        "accepted_evidence": [],
        "quarantined_evidence": [],
        "review_evidence": [],
        "conflicts": [],
        "retrieval_attempts": 1,
        "latency_ms": round(latency, 2),
        "status": status
    }