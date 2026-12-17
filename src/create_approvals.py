import json
from pathlib import Path

path = Path("data/registry/candidate_documents.json")
documents = json.loads(path.read_text(encoding="utf-8"))

output = Path("data/registry/source_approvals.json")

if output.exists():
    print("Approval file already exists.")
else:
    approvals = {
        doc["document_id"]: {
            "filename": doc["filename"],
            "sha256": doc["sha256"],
            "source_url": "",
            "approved": False
        }
        for doc in documents["documents"]
    }

    output.write_text(
        json.dumps(approvals, indent=2),
        encoding="utf-8"
    )

    print("Approval template created.")
    print("Documents:", len(approvals))
