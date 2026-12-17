
from src.verification import verify


def adaptive_retrieve(
    query,
    retrieve_fn,
    initial_k=3,
    max_k=10,
    step=3,
    min_verified=1,
    verify_fn=verify
):
    """Expand retrieval until verified evidence is found."""

    if not 1 <= initial_k <= max_k:
        raise ValueError("Invalid retrieval limits")

    if step < 1 or min_verified < 1:
        raise ValueError("Invalid retrieval settings")

    k = initial_k
    attempts = []

    accepted = []
    rejected = []
    review = []

    seen = set()

    while True:

        passages = retrieve_fn(query, k)

        new_passages = []

        for passage in passages:

            identity = (
                passage.get("document_id"),
                passage.get("chunk_id"),
                passage.get("source"),
                passage.get("page"),
                passage.get("text")
            )

            if identity not in seen:
                seen.add(identity)
                new_passages.append(passage)

        result = verify_fn(query, new_passages)

        accepted.extend(result["accepted"])
        rejected.extend(result["rejected"])
        review.extend(result["review"])

        attempts.append({
            "top_k": k,
            "retrieved": len(passages),
            "new_passages": len(new_passages),
            "verified": len(accepted),
            "rejected": len(rejected),
            "review": len(review)
        })

        if len(accepted) >= min_verified:
            break

        if k >= max_k:
            break

        k = min(k + step, max_k)

    can_answer = len(accepted) >= min_verified

    return {
        "query": query,
        "accepted": accepted,
        "rejected": rejected,
        "review": review,
        "attempts": attempts,
        "total_retrieved": len(seen),
        "retrieval_rounds": len(attempts),
        "can_answer": can_answer,
        "status": (
            "VERIFIED" if can_answer
            else "REFUSED"
        ),
        "refusal_reason": (
            None if can_answer else
            "Insufficient verified evidence "
            "after adaptive retrieval."
        )
    }



