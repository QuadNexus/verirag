
import json
from pathlib import Path
from src.integrity import verify_file_integrity

ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = ROOT / "data" / "trusted_manifest.json"


def load_manifest():
    with open(MANIFEST_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def verify_document(document_id, source, file_path):

    manifest = load_manifest()

    for document in manifest["documents"]:

        if document["document_id"] != document_id:
            continue

        if document["source"] != source:
            return {
                "verified": False,
                "trust_score": 0.0,
                "reason": "Source is not approved"
            }

        if not verify_file_integrity(
            file_path, document["sha256"]
        ):
            return {
                "verified": False,
                "trust_score": 0.0,
                "reason": "Document integrity check failed"
            }

        return {
            "verified": True,
            "trust_score": document["trust_score"],
            "reason": "Source and integrity verified"
        }

    return {
        "verified": False,
        "trust_score": 0.0,
        "reason": "Document not in trusted manifest"
    }


if __name__ == "__main__":

    print("\n--- TEST 1: TRUSTED DOCUMENT ---")

    print(verify_document(
        "DOC001",
        "demo_scholarship_authority",
        ROOT / "data/clean/scholarship_policy.txt"
    ))

    print("\n--- TEST 2: UNKNOWN DOCUMENT ---")

    print(verify_document(
        "DOC999",
        "unknown_source",
        ROOT / "data/poisoned/fake_scholarship_policy.txt"
    ))

    print("\n--- TEST 3: MODIFIED DOCUMENT ---")

    print(verify_document(
        "DOC001",
        "demo_scholarship_authority",
        ROOT / "data/poisoned/fake_scholarship_policy.txt"
    ))

    print("\n--- TEST 4: UNAPPROVED SOURCE ---")

    print(verify_document(
        "DOC001",
        "unknown_source",
        ROOT / "data/clean/scholarship_policy.txt"
    ))
