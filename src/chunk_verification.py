
import json
from pathlib import Path
from src.integrity import (
    calculate_text_hash,
    verify_text_integrity,
    verify_file_integrity
)

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "data/trusted_manifest.json"
CHUNK_MANIFEST = ROOT / "data/trusted_chunks.json"


def generate_demo_chunks():
    """Register canonical chunks from reviewed demo data."""

    manifest = json.loads(
        MANIFEST.read_text(encoding="utf-8")
    )

    chunks = []

    for doc in manifest["documents"]:

        if doc["document_id"] != "DOC001":
            continue

        path = ROOT / doc["path"]

        if not verify_file_integrity(
            path, doc["sha256"]
        ):
            raise ValueError("Trusted file integrity failed")

        text = path.read_text(
            encoding="utf-8"
        ).strip()

        chunks.append({
            "document_id": doc["document_id"],
            "chunk_id": "DOC001_CHUNK001",
            "source": doc["source"],
            "page": 1,
            "text": text,
            "sha256": calculate_text_hash(text)
        })

    CHUNK_MANIFEST.write_text(
        json.dumps({"chunks": chunks}, indent=4),
        encoding="utf-8"
    )

    print("Canonical chunk manifest created!")


def load_trusted_chunks():

    return json.loads(
        CHUNK_MANIFEST.read_text(encoding="utf-8")
    )["chunks"]


def verify_chunk(passage):

    for trusted in load_trusted_chunks():

        if all(
            passage.get(key) == trusted[key]
            for key in (
                "document_id",
                "chunk_id",
                "source",
                "page"
            )
        ):

            if not isinstance(passage.get("text"), str):
                return False

            return verify_text_integrity(
                passage["text"],
                trusted["sha256"]
            )

    return False


if __name__ == "__main__":
    generate_demo_chunks()
