import json
from pathlib import Path
from functools import lru_cache

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROOT = Path(__file__).resolve().parent.parent


@lru_cache(maxsize=1)
def load_index():
    path = ROOT / "data/processed/chunks.json"

    chunks = json.loads(
        path.read_text(encoding="utf-8")
    )

    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2)
    )

    vectors = vectorizer.fit_transform(
        [chunk["text"] for chunk in chunks]
    )

    return chunks, vectorizer, vectors


def retrieve(query, k=5):
    chunks, vectorizer, vectors = load_index()

    query_vector = vectorizer.transform([query])

    scores = cosine_similarity(
        query_vector, vectors
    )[0]

    indices = scores.argsort()[::-1][:k]

    results = []

    for index in indices:
        if scores[index] > 0:
            passage = chunks[index].copy()
            passage["similarity_score"] = float(scores[index])
            passage["title"] = passage["source"]
            results.append(passage)

    return results
