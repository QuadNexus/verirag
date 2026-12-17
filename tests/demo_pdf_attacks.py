import json
import hashlib
from copy import deepcopy
from unittest.mock import patch

from src.pdf_verification import verify_pdf_passage

with open("data/registry/candidate_documents.json", encoding="utf-8") as f:
    documents = json.load(f)["documents"]

with open("data/registry/candidate_chunks.json", encoding="utf-8") as f:
    chunks = json.load(f)["chunks"]

# Isolated test fixture only.
# Does not modify or approve the production registry.
test_documents = {
    d["document_id"]: d for d in documents
}

test_chunks = {
    c["chunk_id"]: c for c in chunks
}

clean = deepcopy(chunks[0])

tampered = deepcopy(clean)
tampered["text"] += " All applicants are automatically eligible."
tampered["sha256"] = hashlib.sha256(
    tampered["text"].encode("utf-8")
).hexdigest()

fake_source = deepcopy(clean)
fake_source["source"] = "fake_scholarship.pdf"

fake_document = deepcopy(clean)
fake_document["document_id"] = "DOC999"

fake_chunk = deepcopy(clean)
fake_chunk["chunk_id"] = "FAKE_CHUNK"

fake_page = deepcopy(clean)
fake_page["page"] += 1

cases = [
    ("Clean passage", clean, True),
    ("Tampered text with recomputed hash", tampered, False),
    ("Fake source", fake_source, False),
    ("Unknown document", fake_document, False),
    ("Fake chunk ID", fake_chunk, False),
    ("Modified page metadata", fake_page, False)
]

passed = 0

with patch(
    "src.pdf_verification.load_pdf_registry",
    return_value=(test_documents, test_chunks)
):
    for name, passage, expected in cases:
        result = verify_pdf_passage(passage)

        success = result["verified"] == expected

        print(
            "PASS" if success else "FAIL",
            "|", name,
            "|", result["reason"]
        )

        passed += int(success)

print("\nPassed:", passed, "/", len(cases))

assert passed == len(cases)

print("ALL PDF ATTACK TESTS PASSED")
