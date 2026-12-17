
import json
from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4

ROOT = Path(__file__).resolve().parent.parent

LOG_PATH = ROOT / "results" / "quarantine_log.json"


def quarantine_passage(
    passage,
    reason,
    trust_score,
    decision="REJECT",
    log_path=LOG_PATH
):
    """Record evidence excluded from answer generation."""

    if decision not in {"REJECT", "REVIEW"}:
        raise ValueError("Invalid quarantine decision")

    log_path = Path(log_path)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    entry = {
        "event_id": str(uuid4()),
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "document_id": passage.get("document_id"),
        "chunk_id": passage.get("chunk_id"),
        "source": passage.get("source"),
        "page": passage.get("page"),
        "reason": reason,
        "trust_score": trust_score,
        "decision": decision
    }

    records = load_quarantine_log(log_path)
    records.append(entry)

    with open(log_path, "w", encoding="utf-8") as file:
        json.dump(records, file, indent=4)

    return entry


def load_quarantine_log(log_path=LOG_PATH):
    """Read recorded security events."""

    log_path = Path(log_path)

    if not log_path.exists():
        return []

    with open(log_path, "r", encoding="utf-8") as file:
        return json.load(file)


def get_quarantine_summary(log_path=LOG_PATH):
    """Generate statistics for the dashboard."""

    records = load_quarantine_log(log_path)

    reasons = {}

    for record in records:
        reason = record["reason"]
        reasons[reason] = reasons.get(reason, 0) + 1

    return {
        "total_events": len(records),
        "rejected": sum(
            r["decision"] == "REJECT"
            for r in records
        ),
        "under_review": sum(
            r["decision"] == "REVIEW"
            for r in records
        ),
        "reasons": reasons
    }


if __name__ == "__main__":

    suspicious_passage = {
        "document_id": "DOC999",
        "chunk_id": "CHUNK001",
        "source": "unknown_source",
        "page": 1,
        "text": "Scholarship amount is Rs. 75000."
    }

    entry = quarantine_passage(
        suspicious_passage,
        reason="Unapproved document source",
        trust_score=0.0
    )

    print("QUARANTINE EVENT RECORDED")
    print(json.dumps(entry, indent=4))

    print("\nQUARANTINE SUMMARY")
    print(get_quarantine_summary())
