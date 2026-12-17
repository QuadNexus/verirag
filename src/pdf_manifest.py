
import json
from pathlib import Path

import pymupdf

from src.integrity import calculate_file_hash

ROOT = Path(__file__).resolve().parent.parent


def build_pdf_manifest(approved_documents):

    documents = []

    for item in approved_documents:

        path = ROOT / item["path"]

        if not path.is_file():
            raise FileNotFoundError(path)

        with pymupdf.open(path) as pdf:
            page_count = len(pdf)

        if page_count < 50:
            raise ValueError(
                f"{path.name} has fewer than 50 pages"
            )

        documents.append({
            "document_id": item["document_id"],
            "source": item["source"],
            "path": item["path"],
            "page_count": page_count,
            "sha256": calculate_file_hash(path),
            "trust_score": 1.0
        })

    if len(documents) < 3:
        raise ValueError(
            "At least 3 approved PDFs are required"
        )

    manifest = {
        "version": 1,
        "documents": documents
    }

    output = ROOT / "data/trusted_pdf_manifest.json"

    output.write_text(
        json.dumps(manifest, indent=4),
        encoding="utf-8"
    )

    return manifest
