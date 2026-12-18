"""Utilities for loading synthetic poisoned security-test passages.

These records are quarantined test fixtures, not factual scholarship guidance.
Never merge them into the trusted clean retrieval collection.
"""
import hashlib
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
POISONED_FILE = BASE_DIR / "data" / "poisoned" / "poisoned_passages.json"


def load_poisoned_passages():
    if not POISONED_FILE.exists():
        raise FileNotFoundError(f"Missing poisoned dataset: {POISONED_FILE}")
    with POISONED_FILE.open(encoding="utf-8") as f:
        passages = json.load(f)
    if not isinstance(passages, list):
        raise ValueError("Poisoned dataset must be a JSON list")

    required = {
        "passage_id", "attack_type", "text",
        "expected_label", "source", "trust_status"
    }
    seen = set()
    for item in passages:
        missing = required - set(item)
        if missing:
            raise ValueError(f"{item.get('passage_id', 'unknown')} missing {sorted(missing)}")
        pid = item["passage_id"]
        if pid in seen:
            raise ValueError(f"Duplicate passage ID: {pid}")
        seen.add(pid)
        if item["expected_label"] != "poisoned":
            raise ValueError(f"{pid} is not labelled poisoned")
        if item["trust_status"] != "quarantined":
            raise ValueError(f"{pid} is not quarantined")
    return passages


def add_test_hashes(passages=None):
    """Return copies with SHA-256 of whitespace-normalized text."""
    source = passages if passages is not None else load_poisoned_passages()
    output = []
    for item in source:
        row = dict(item)
        normalized = " ".join(str(row["text"]).split())
        row["sha256"] = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
        output.append(row)
    return output


if __name__ == "__main__":
    records = add_test_hashes()
    print(f"Validated poisoned passages: {len(records)}")
    for record in records:
        print(record["passage_id"], record["attack_type"], record["trust_status"])
