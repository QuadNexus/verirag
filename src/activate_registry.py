import json
from pathlib import Path
from urllib.parse import urlparse
from src.integrity import verify_file_integrity

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "data" / "registry"


def activate_registry():
    path = REGISTRY / "candidate_documents.json"

    registry = json.loads(
        path.read_text(encoding="utf-8")
    )

    approvals = json.loads(
        (REGISTRY / "source_approvals.json")
        .read_text(encoding="utf-8")
    )

    approved_count = 0

    for doc in registry["documents"]:
        approval = approvals.get(doc["document_id"], {})
        url = approval.get("source_url", "").strip()
        parsed = urlparse(url)

        approved = (
            approval.get("approved") is True
            and approval.get("filename") == doc["filename"]
            and approval.get("sha256") == doc["sha256"]
            and parsed.scheme == "https"
            and bool(parsed.hostname)
            and verify_file_integrity(
                ROOT / doc["path"],
                doc["sha256"]
            )
        )

        doc["approved"] = approved
        doc["source_url"] = url if approved else None
        doc["trust_score"] = 1.0 if approved else 0.0

        approved_count += int(approved)

        print(
            doc["document_id"],
            "|", "APPROVED" if approved else "PENDING"
        )

    registry["status"] = (
        "ACTIVE"
        if approved_count == len(registry["documents"])
        else "PARTIAL" if approved_count
        else "PENDING_APPROVAL"
    )

    path.write_text(
        json.dumps(registry, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print("\nApproved:", approved_count)
    print("Total:", len(registry["documents"]))
    print("Status:", registry["status"])


if __name__ == "__main__":
    activate_registry()
