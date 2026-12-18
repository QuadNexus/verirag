import json
import hashlib
from pathlib import Path
import pymupdf

root = Path("../verirag-data-review")

manifest = json.loads(
    (root / "data/processed/manifest.json")
    .read_text(encoding="utf-8")
)

valid = 0
failed = 0
large_pdfs = 0
total_pages = 0

print("\n===== PDF INTEGRITY VALIDATION =====\n")

for entry in manifest:
    path = root / "data/clean" / entry["filename"]

    if not path.is_file():
        print("MISSING:", entry["filename"])
        failed += 1
        continue

    actual_hash = hashlib.sha256(
        path.read_bytes()
    ).hexdigest()

    with pymupdf.open(path) as pdf:
        actual_pages = len(pdf)

    total_pages += actual_pages

    hash_ok = actual_hash == entry["sha256"]
    pages_ok = actual_pages == entry["page_count"]

    if hash_ok and pages_ok:
        valid += 1
        status = "PASS"

        if actual_pages >= 50:
            large_pdfs += 1
    else:
        failed += 1
        status = "FAIL"

    print(
        entry["document_id"],
        "|", actual_pages, "pages",
        "|", status,
        "|", entry["filename"]
    )

print("\n===== SUMMARY =====")
print("Total PDFs:", len(manifest))
print("Total pages:", total_pages)
print("Valid PDFs:", valid)
print("Failed PDFs:", failed)
print("Validated PDFs with 50+ pages:", large_pdfs)

assert len(manifest) == 13
assert failed == 0, "PDF validation failed"
assert large_pdfs >= 3, "Dataset requirement not met"

print("\nALL PDF VALIDATION CHECKS PASSED")
