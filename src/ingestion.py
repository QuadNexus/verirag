
"""
VeriRAG - Document Ingestion Module

Responsibilities:
1. Read trusted PDF documents.
2. Extract text page by page.
3. Normalize and split text into chunks.
4. Generate document and chunk IDs.
5. Calculate SHA-256 fingerprints.
6. Generate chunks.json and manifest.json.

Input:
    data/clean/*.pdf

Output:
    data/processed/chunks.json
    data/processed/manifest.json
"""

import fitz
import hashlib
import json
import re

from pathlib import Path
from datetime import datetime, timezone


# ==========================================================
# 1. PROJECT CONFIGURATION
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
CLEAN_DIR = DATA_DIR / "clean"
PROCESSED_DIR = DATA_DIR / "processed"

CHUNK_SIZE = 450
CHUNK_OVERLAP = 50

CHUNKS_FILE = PROCESSED_DIR / "chunks.json"
MANIFEST_FILE = PROCESSED_DIR / "manifest.json"


# ==========================================================
# 2. TEXT NORMALIZATION
# ==========================================================

def normalize_text(text):
    """
    Normalize whitespace consistently.

    This same normalization must be used by the
    security module when calculating chunk fingerprints.
    """

    return re.sub(r"\s+", " ", text).strip()


# ==========================================================
# 3. SHA-256 HASHING
# ==========================================================

def calculate_file_hash(file_path):
    """
    Calculate SHA-256 of the original PDF bytes.
    """

    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for block in iter(lambda: file.read(65536), b""):
            sha256.update(block)

    return sha256.hexdigest()


def calculate_chunk_hash(text):
    """
    Calculate SHA-256 of normalized chunk text.
    """

    normalized = normalize_text(text)

    return hashlib.sha256(
        normalized.encode("utf-8")
    ).hexdigest()


# ==========================================================
# 4. PDF TEXT EXTRACTION
# ==========================================================

def extract_pdf_text(pdf_path):
    """
    Extract text from each PDF page.

    Page numbering starts from 1.
    Empty pages are skipped.
    """

    extracted_pages = []

    with fitz.open(pdf_path) as document:

        page_count = len(document)

        for page_index, page in enumerate(document):

            text = page.get_text("text")
            text = normalize_text(text)

            if not text:
                continue

            extracted_pages.append({
                "page": page_index + 1,
                "text": text
            })

    return extracted_pages, page_count


# ==========================================================
# 5. TEXT CHUNKING
# ==========================================================

def create_chunks(
    pages,
    document_id,
    source,
    document_hash
):
    """
    Divide extracted text into word-based chunks.

    Chunk size: 450 words
    Overlap: 50 words

    Chunk numbering is unique within each document.
    """

    all_chunks = []

    chunk_number = 1

    step_size = CHUNK_SIZE - CHUNK_OVERLAP

    for page_data in pages:

        words = page_data["text"].split()

        if not words:
            continue

        start = 0

        while start < len(words):

            end = min(start + CHUNK_SIZE, len(words))

            chunk_text = " ".join(words[start:end])

            chunk_hash = calculate_chunk_hash(chunk_text)

            chunk_id = (
                f"{document_id}_"
                f"P{page_data['page']:03d}_"
                f"C{chunk_number:03d}"
            )

            chunk = {
                "document_id": document_id,
                "chunk_id": chunk_id,
                "source": source,
                "page": page_data["page"],
                "text": chunk_text,
                "sha256": chunk_hash
            }

            all_chunks.append(chunk)

            chunk_number += 1

            if end == len(words):
                break

            start += step_size

    return all_chunks


# ==========================================================
# 6. PROCESS ONE PDF
# ==========================================================

def process_pdf(pdf_path, document_id):
    """
    Process one PDF and return:
    - Extracted chunks
    - Trusted document manifest entry
    """

    pdf_path = Path(pdf_path)

    print(f"\nProcessing: {pdf_path.name}")

    # Hash original PDF
    document_hash = calculate_file_hash(pdf_path)

    # Extract PDF text
    pages, page_count = extract_pdf_text(pdf_path)

    # Generate chunks
    chunks = create_chunks(
        pages=pages,
        document_id=document_id,
        source=pdf_path.name,
        document_hash=document_hash
    )

    manifest_entry = {
        "document_id": document_id,
        "filename": pdf_path.name,
        "source": pdf_path.name,
        "page_count": page_count,
        "sha256": document_hash,
        "chunk_count": len(chunks),
        "normalization": "whitespace_collapse_strip_v1",
        "chunk_size": CHUNK_SIZE,
        "chunk_overlap": CHUNK_OVERLAP,
        "processed_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    print(f"Pages: {page_count}")
    print(f"Extracted pages: {len(pages)}")
    print(f"Chunks generated: {len(chunks)}")

    return chunks, manifest_entry


# ==========================================================
# 7. PROCESS ALL TRUSTED PDFs
# ==========================================================

def ingest_all():
    """
    Process every PDF inside data/clean/.

    Generates:
        data/processed/chunks.json
        data/processed/manifest.json
    """

    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    pdf_files = sorted(
        CLEAN_DIR.glob("*.pdf"),
        key=lambda path: path.name.lower()
    )

    if not pdf_files:

        print("\nERROR: No PDF documents found.")
        print(f"Please place PDFs inside: {CLEAN_DIR}")

        return

    all_chunks = []
    manifest = []
    failed_documents = []

    print("\n===================================")
    print("       VeriRAG INGESTION")
    print("===================================")

    for index, pdf_path in enumerate(pdf_files, start=1):

        document_id = f"DOC{index:03d}"

        try:

            chunks, manifest_entry = process_pdf(
                pdf_path,
                document_id
            )

            all_chunks.extend(chunks)
            manifest.append(manifest_entry)

        except Exception as error:

            print(f"FAILED: {pdf_path.name}")
            print(f"Reason: {error}")

            failed_documents.append({
                "filename": pdf_path.name,
                "error": str(error)
            })

    # Save processed chunks
    with open(
        CHUNKS_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            all_chunks,
            file,
            indent=4,
            ensure_ascii=False
        )

    # Save document manifest
    with open(
        MANIFEST_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            manifest,
            file,
            indent=4,
            ensure_ascii=False
        )

    # Print final summary
    print("\n===================================")
    print("       INGESTION SUMMARY")
    print("===================================")

    print(f"PDFs discovered: {len(pdf_files)}")
    print(f"PDFs processed: {len(manifest)}")
    print(f"PDFs failed: {len(failed_documents)}")
    print(f"Total chunks: {len(all_chunks)}")

    print(f"\nChunks saved to: {CHUNKS_FILE}")
    print(f"Manifest saved to: {MANIFEST_FILE}")

    if failed_documents:

        print("\nFailed documents:")

        for item in failed_documents:
            print(item["filename"], "-", item["error"])

    print("\nIngestion completed.")


# ==========================================================
# 8. PROGRAM ENTRY POINT
# ==========================================================

if __name__ == "__main__":
    ingest_all()
