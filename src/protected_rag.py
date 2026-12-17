import time

from src.adaptive_retrieval import adaptive_retrieve
from src.pdf_security_pipeline import verify
from src.pdf_retrieval import retrieve
from src.llm import generate_answer


def protected_rag(query, k=3, retrieve_fn=None):
    start = time.perf_counter()

    if retrieve_fn is None:
        retrieve_fn = retrieve

    result = adaptive_retrieve(
        query,
        retrieve_fn=retrieve_fn,
        initial_k=k,
        max_k=max(10, k),
        verify_fn=verify
    )

    accepted = result["accepted"]
    rejected = result["rejected"]
    review = result["review"]

    relevant = [
        p for p in accepted
        if p.get("similarity_score", 0) > 0
    ]

    if result["can_answer"] and relevant:
        evidence = [
            {
                "document_id": p["document_id"],
                "chunk_id": p["chunk_id"],
                "source": p["source"],
                "title": p["source"],
                "page": p["page"],
                "text": p["text"]
            }
            for p in relevant
        ]

        answer = generate_answer(query, evidence)
        status = "generated"
    else:
        answer = (
            "I cannot provide a reliable answer because "
            "insufficient verified evidence is available."
        )
        status = "refused"

    return {
        "mode": "verirag",
        "question": query,
        "answer": answer,
        "citations": [],
        "retrieved_evidence": accepted + rejected + review,
        "accepted_evidence": accepted,
        "quarantined_evidence": rejected,
        "review_evidence": review,
        "conflicts": [
            p for p in review
            if p.get("consistency_status") == "REVIEW"
        ],
        "retrieval_attempts": result["retrieval_rounds"],
        "attempts": result["attempts"],
        "latency_ms": round(
            (time.perf_counter() - start) * 1000, 2
        ),
        "status": status
    }
