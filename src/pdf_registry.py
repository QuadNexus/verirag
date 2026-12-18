import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "data" / "registry"


def load_pdf_registry():
    documents = json.loads(
        (REGISTRY / "candidate_documents.json")
        .read_text(encoding="utf-8")
    )

    chunks = json.loads(
        (REGISTRY / "candidate_chunks.json")
        .read_text(encoding="utf-8")
    )

    approved_documents = {
        doc["document_id"]: doc
        for doc in documents["documents"]
        if doc.get("approved") is True
        and doc.get("source_url")
    }

    approved_chunks = {
        chunk["chunk_id"]: chunk
        for chunk in chunks["chunks"]
        if chunk["document_id"] in approved_documents
    }

    return approved_documents, approved_chunks
