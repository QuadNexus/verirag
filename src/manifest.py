
import json
from pathlib import Path
from src.integrity import calculate_file_hash

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "data" / "trusted_manifest.json"


def generate_manifest():
    # Only explicitly reviewed documents are registered.
    approved_documents = [
        {
            "document_id": "DOC001",
            "source": "demo_scholarship_authority",
            "path": "data/clean/scholarship_policy.txt",
            "trust_score": 1.0
        }
    ]

    for document in approved_documents:
        file_path = ROOT / document["path"]
        document["sha256"] = calculate_file_hash(file_path)

    manifest = {
        "version": 1,
        "documents": approved_documents
    }

    with open(MANIFEST_PATH, "w", encoding="utf-8") as file:
        json.dump(manifest, file, indent=4)

    print("Trusted manifest generated successfully!")
    print("Approved documents:", len(approved_documents))


if __name__ == "__main__":
    generate_manifest()
