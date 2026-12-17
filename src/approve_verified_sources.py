import json
import hashlib
from pathlib import Path
approval_path = Path("data/registry/source_approvals.json")
approvals = json.loads(approval_path.read_text(encoding="utf-8"))
urls = json.loads(Path("data/source_urls.json").read_text())
verified_ids = {
    "DOC001", "DOC003", "DOC007", "DOC008",
    "DOC010", "DOC011", "DOC012"
}
for doc_id, entry in approvals.items():
    info = urls[doc_id]
    assert entry["filename"] == info["filename"]
    local = Path("data/clean") / entry["filename"]
    actual_hash = hashlib.sha256(local.read_bytes()).hexdigest()
    assert actual_hash == entry["sha256"]
    entry["source_url"] = info["url"]
    entry["approved"] = doc_id in verified_ids
    print(doc_id, "APPROVED" if entry["approved"] else "PENDING")
approval_path.write_text(
    json.dumps(approvals, indent=2),
    encoding="utf-8"
)
print("Approved:", sum(e["approved"] for e in approvals.values()))
