from pathlib import Path

from src.pdf_registry import load_pdf_registry
from src.integrity import (
    verify_file_integrity,
    verify_text_integrity
)
from src.schema import validate_passage

ROOT = Path(__file__).resolve().parent.parent


def verify_pdf_passage(passage):
    validation = validate_passage(passage)

    if not validation["valid"]:
        return {
            "verified": False,
            "reason": "Invalid passage schema"
        }

    documents, chunks = load_pdf_registry()

    document = documents.get(passage["document_id"])

    if not document:
        return {
            "verified": False,
            "reason": "Document not approved"
        }

    if passage["source"] != document["source"]:
        return {
            "verified": False,
            "reason": "Source mismatch"
        }

    if not verify_file_integrity(
        ROOT / document["path"],
        document["sha256"]
    ):
        return {
            "verified": False,
            "reason": "PDF integrity check failed"
        }

    canonical = chunks.get(passage["chunk_id"])

    if not canonical:
        return {
            "verified": False,
            "reason": "Unknown chunk"
        }

    for field in ("document_id", "source", "page"):
        if passage[field] != canonical[field]:
            return {
                "verified": False,
                "reason": f"Metadata mismatch: {field}"
            }

    if not verify_text_integrity(
        passage["text"],
        canonical["sha256"]
    ):
        return {
            "verified": False,
            "reason": "Chunk integrity check failed"
        }

    return {
        "verified": True,
        "reason": "Source, PDF and chunk verified"
    }
