import hashlib
import json
import re

from pathlib import Path
from collections import Counter

import pymupdf

ROOT = Path(__file__).resolve().parent.parent

DATA = ROOT / "data"
CLEAN = DATA / "clean"
PROCESSED = DATA / "processed"
REGISTRY = DATA / "registry"

NORMALIZATION = "whitespace_collapse_strip_v1"
CHUNK_SIZE = 450
CHUNK_OVERLAP = 50


def require(condition, message):
    if not condition:
        raise ValueError(message)


def normalize_text(text):
    return re.sub(r"\s+", " ", text).strip()


def text_hash(text):
    return hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()


def file_hash(path):
    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


def read_json(path):
    return json.loads(
        path.read_text(encoding="utf-8")
    )


def reconstruct_chunks(pdf_path, document_id, source):
    chunks = []
    chunk_number = 1

    with pymupdf.open(pdf_path) as pdf:
        page_count = len(pdf)

        for page_number, page in enumerate(pdf, start=1):
            text = normalize_text(page.get_text("text"))
            words = text.split()

            start = 0

            while start < len(words):
                end = min(start + CHUNK_SIZE, len(words))
                chunk_text = " ".join(words[start:end])

                chunks.append({
                    "document_id": document_id,
                    "chunk_id": (
                        f"{document_id}_"
                        f"P{page_number:03d}_"
                        f"C{chunk_number:03d}"
                    ),
                    "source": source,
                    "page": page_number,
                    "text": chunk_text,
                    "sha256": text_hash(chunk_text)
                })

                chunk_number += 1

                if end == len(words):
                    break

                start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks, page_count


def build_registry():
    manifest = read_json(
        PROCESSED / "manifest.json"
    )

    supplied_chunks = read_json(
        PROCESSED / "chunks.json"
    )

    documents = []
    canonical_chunks = []
    document_ids = set()
    filenames = set()

    print("\n===== BUILDING SECURITY REGISTRY =====\n")

    for entry in manifest:
        document_id = entry["document_id"]
        filename = entry["filename"]

        require(
            document_id not in document_ids,
            f"Duplicate document ID: {document_id}"
        )

        require(
            filename not in filenames,
            f"Duplicate filename: {filename}"
        )

        require(
            Path(filename).name == filename,
            f"Invalid filename: {filename}"
        )

        require(
            entry["source"] == filename,
            f"Source mismatch: {document_id}"
        )

        require(
            entry["normalization"] == NORMALIZATION
            and entry["chunk_size"] == CHUNK_SIZE
            and entry["chunk_overlap"] == CHUNK_OVERLAP,
            f"Ingestion configuration mismatch: {document_id}"
        )

        document_ids.add(document_id)
        filenames.add(filename)

        pdf_path = CLEAN / filename

        require(
            pdf_path.is_file(),
            f"Missing PDF: {filename}"
        )

        actual_hash = file_hash(pdf_path)

        require(
            actual_hash == entry["sha256"],
            f"PDF hash mismatch: {filename}"
        )

        reconstructed, page_count = reconstruct_chunks(
            pdf_path,
            document_id,
            entry["source"]
        )

        require(
            page_count == entry["page_count"],
            f"Page count mismatch: {filename}"
        )

        require(
            len(reconstructed) == entry["chunk_count"],
            f"Chunk count mismatch: {filename}"
        )

        documents.append({
            "document_id": document_id,
            "filename": filename,
            "source": entry["source"],
            "source_url": None,
            "path": f"data/clean/{filename}",
            "sha256": actual_hash,
            "page_count": page_count,
            "chunk_count": len(reconstructed),
            "normalization": NORMALIZATION,
            "approved": False,
            "trust_score": 0.0
        })

        canonical_chunks.extend(reconstructed)

        print(
            "PASS:", document_id,
            "|", page_count, "pages",
            "|", len(reconstructed), "chunks"
        )

    expected = {
        c["chunk_id"]: c
        for c in canonical_chunks
    }

    supplied = {
        c["chunk_id"]: c
        for c in supplied_chunks
    }

    require(
        len(expected) == len(canonical_chunks),
        "Duplicate reconstructed chunk IDs"
    )

    require(
        len(supplied) == len(supplied_chunks),
        "Duplicate supplied chunk IDs"
    )

    require(
        expected.keys() == supplied.keys(),
        "Chunk ID sets do not match"
    )

    for chunk_id, chunk in expected.items():
        require(
            chunk == supplied[chunk_id],
            f"Canonical chunk mismatch: {chunk_id}"
        )

    large_pdfs = sum(
        d["page_count"] >= 50
        for d in documents
    )

    require(
        large_pdfs >= 3,
        "Minimum PDF requirement not met"
    )

    REGISTRY.mkdir(parents=True, exist_ok=True)

    document_registry = {
        "version": 1,
        "status": "PENDING_APPROVAL",
        "documents": documents
    }

    chunk_registry = {
        "version": 1,
        "status": "PENDING_APPROVAL",
        "normalization": NORMALIZATION,
        "chunks": canonical_chunks
    }

    outputs = {
        "candidate_documents.json": document_registry,
        "candidate_chunks.json": chunk_registry
    }

    for filename, content in outputs.items():
        path = REGISTRY / filename

        with path.open("w", encoding="utf-8") as file:
            json.dump(
                content,
                file,
                indent=2,
                ensure_ascii=False
            )

    print("\n===== REGISTRY SUMMARY =====")
    print("Documents:", len(documents))
    print("Canonical chunks:", len(canonical_chunks))
    print("Matching supplied chunks:", len(supplied))
    print("PDFs with 50+ pages:", large_pdfs)
    print("Status: PENDING_APPROVAL")
    print("Registry directory:", REGISTRY)
    print("\nALL REGISTRY VALIDATION CHECKS PASSED")


if __name__ == "__main__":
    build_registry()
