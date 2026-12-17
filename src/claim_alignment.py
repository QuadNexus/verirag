
from functools import lru_cache
from sentence_transformers import SentenceTransformer


MODEL_NAME = "all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def load_alignment_model():
    return SentenceTransformer(MODEL_NAME)


def find_related_evidence(
    candidate_text,
    trusted_passages,
    threshold=0.65,
    top_k=3
):
    if not candidate_text.strip() or not trusted_passages:
        return []

    model = load_alignment_model()

    texts = [
        candidate_text,
        *[p["text"] for p in trusted_passages]
    ]

    embeddings = model.encode(
        texts,
        normalize_embeddings=True
    )

    candidate_embedding = embeddings[0]
    trusted_embeddings = embeddings[1:]

    similarities = (
        trusted_embeddings @ candidate_embedding
    )

    matches = []

    for passage, similarity in zip(
        trusted_passages, similarities
    ):
        score = float(similarity)

        if score >= threshold:
            matches.append({
                **passage,
                "alignment_score": round(score, 4)
            })

    matches.sort(
        key=lambda x: x["alignment_score"],
        reverse=True
    )

    return matches[:top_k]
