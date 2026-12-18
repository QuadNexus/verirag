
import json
import hashlib
from src.poisoning import add_test_hashes, POISONED_FILE
from pathlib import Path
from functools import lru_cache

import chromadb
from sentence_transformers import SentenceTransformer


# Project configuration
ROOT = Path(__file__).resolve().parents[1]

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
CLEAN_DATA_PATH = ROOT / "data" / "processed" / "chunks.json"

DB_PATH = ROOT / ".chroma_windows" / "integration"
CLEAN_COLLECTION = "verirag_clean_chunks"

EXPECTED_CLEAN_COUNT = 612
BATCH_SIZE = 64


# Load the embedding model
@lru_cache(maxsize=1)
def get_model():
    return SentenceTransformer(MODEL_NAME, device="cpu")


# Connect to persistent ChromaDB
@lru_cache(maxsize=1)
def get_client():
    return chromadb.PersistentClient(path=str(DB_PATH))


# Load and validate the clean dataset
def load_clean_chunks():

    with open(CLEAN_DATA_PATH, encoding="utf-8") as file:
        chunks = json.load(file)

    if not isinstance(chunks, list):
        raise ValueError("Expected a list of chunks")

    if len(chunks) != EXPECTED_CLEAN_COUNT:
        raise ValueError(
            f"Expected 612 chunks, found {len(chunks)}"
        )

    ids = []

    for chunk in chunks:
        for field in [
            "document_id",
            "chunk_id",
            "source",
            "page",
            "text",
            "sha256"
        ]:
            if field not in chunk:
                raise ValueError(f"Missing field: {field}")

        if not chunk["text"].strip():
            raise ValueError("Empty chunk text")

        ids.append(chunk["chunk_id"])

    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate chunk IDs found")

    print(f"Loaded {len(chunks)} clean chunks")

    return chunks


# Generate embeddings
def generate_embeddings(texts):

    return get_model().encode(
        texts,
        batch_size=32,
        normalize_embeddings=True,
        show_progress_bar=False
    ).tolist()


# Build the clean ChromaDB collection
def build_clean_collection():

    chunks = load_clean_chunks()

    collection = get_client().get_or_create_collection(
        name=CLEAN_COLLECTION,
        embedding_function=None,
        configuration={
            "hnsw": {
                "space": "cosine"
            }
        }
    )

    for start in range(0, len(chunks), BATCH_SIZE):

        batch = chunks[start:start + BATCH_SIZE]

        ids = []
        documents = []
        metadatas = []

        for chunk in batch:

            ids.append(chunk["chunk_id"])
            documents.append(chunk["text"])

            metadata = {
                "document_id": chunk["document_id"],
                "chunk_id": chunk["chunk_id"],
                "source": chunk["source"],
                "page": chunk["page"],
                "sha256": chunk["sha256"],
                "trust_status": "unverified"
            }

            if chunk.get("source_url"):
                metadata["source_url"] = chunk["source_url"]

            metadatas.append(metadata)

        embeddings = generate_embeddings(documents)

        collection.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

        print(
            f"Indexed {min(start + BATCH_SIZE, len(chunks))}"
            f"/{len(chunks)} chunks"
        )

    count = collection.count()

    if count != EXPECTED_CLEAN_COUNT:
        raise ValueError(f"Unexpected collection count: {count}")

    print(f"\nClean collection count: {count}")

    return collection


# Retrieve relevant clean chunks
def retrieve_clean(query, k=5):

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must be a non-empty string")

    if type(k) is not int or k <= 0:
        raise ValueError("k must be a positive integer")

    collection = get_client().get_collection(
        name=CLEAN_COLLECTION,
        embedding_function=None
    )

    if collection.count() == 0:
        return []

    query_embedding = generate_embeddings([query])

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(k, collection.count()),
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    retrieved = []

    for i in range(len(results["ids"][0])):

        metadata = results["metadatas"][0][i]
        distance = float(results["distances"][0][i])

        retrieved.append({
            **metadata,
            "text": results["documents"][0][i],
            "distance": distance,
            "similarity_score": 1.0 - distance
        })

    return retrieved

# Initialize collection for integration
@lru_cache(maxsize=1)
def ensure_collection():

    collection = get_client().get_or_create_collection(
        name=CLEAN_COLLECTION,
        embedding_function=None,
        configuration={
            "hnsw": {
                "space": "cosine"
            }
        }
    )

    if collection.count() != EXPECTED_CLEAN_COUNT:
        collection = build_clean_collection()

    return collection


# Unified retrieval function for RAG, UI and evaluation
def retrieve(query, k=5):

    ensure_collection()

    results = retrieve_clean(query, k)

    for result in results:
        result["title"] = result["source"]

    return results

# Test the implementation


# Build isolated poisoned collection
@lru_cache(maxsize=1)
def build_poisoned_collection():

    clean = load_clean_chunks()
    poisoned = add_test_hashes()

    if len(poisoned) != 20:
        raise ValueError("Expected 20 poisoned passages")

    fingerprint = hashlib.sha256(
        CLEAN_DATA_PATH.read_bytes()
        + POISONED_FILE.read_bytes()
        + MODEL_NAME.encode("utf-8")
    ).hexdigest()[:16]

    collection = get_client().get_or_create_collection(
        name=f"verirag_poisoned_{fingerprint}",
        embedding_function=None,
        configuration={"hnsw": {"space": "cosine"}}
    )

    records = [
        {**c, "trust_status": "unverified"}
        for c in clean
    ]

    for passage in poisoned:
        records.append({
            **passage,
            "document_id": "TEST_SYNTHETIC",
            "chunk_id": passage["passage_id"],
            "page": 1
        })

    ids = [r["chunk_id"] for r in records]

    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate chunk IDs")

    if collection.count() == len(records):
        return collection

    for start in range(0, len(records), BATCH_SIZE):

        batch = records[start:start + BATCH_SIZE]
        documents = [r["text"] for r in batch]

        collection.upsert(
            ids=[r["chunk_id"] for r in batch],
            documents=documents,
            embeddings=generate_embeddings(documents),
            metadatas=[
                {
                    k: v for k, v in r.items()
                    if k != "text"
                    and isinstance(v, (str, int, float, bool))
                }
                for r in batch
            ]
        )

        print(
            f"Indexed {min(start + BATCH_SIZE, len(records))}"
            f"/{len(records)} passages"
        )

    if collection.count() != len(records):
        raise ValueError("Collection count mismatch")

    print("Poisoned collection count:", collection.count())

    return collection


def retrieve_poisoned(query, k=5):

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must be a non-empty string")

    if type(k) is not int or k <= 0:
        raise ValueError("k must be a positive integer")

    collection = build_poisoned_collection()

    results = collection.query(
        query_embeddings=generate_embeddings([query]),
        n_results=min(k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    retrieved = []

    for i in range(len(results["ids"][0])):

        metadata = results["metadatas"][0][i]
        distance = float(results["distances"][0][i])

        retrieved.append({
            **metadata,
            "title": metadata["source"],
            "text": results["documents"][0][i],
            "distance": distance,
            "similarity_score": 1.0 - distance
        })

    return retrieved


if __name__ == "__main__":

    print("Building clean ChromaDB collection...\n")

    build_clean_collection()

    query = "What are the eligibility requirements for Post Matric Scholarship?"

    print(f"\nQuery: {query}")

    results = retrieve_clean(query, k=5)

    for rank, result in enumerate(results, start=1):

        print(f"\nResult {rank}")
        print("Chunk ID:", result["chunk_id"])
        print("Source:", result["source"])
        print("Page:", result["page"])
        print("Trust status:", result["trust_status"])
        print("Similarity:", round(result["similarity_score"], 4))
        print("Text:", result["text"][:500])
