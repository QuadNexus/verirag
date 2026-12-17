
import hashlib
from pathlib import Path
import hmac


def calculate_file_hash(file_path):
    """Generate SHA-256 fingerprint of a file."""
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for block in iter(lambda: file.read(4096), b""):
            sha256.update(block)

    return sha256.hexdigest()


def calculate_text_hash(text):
    """Generate SHA-256 fingerprint of a text passage."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def verify_file_integrity(file_path, expected_hash):
    """Verify a file against its trusted hash."""
    if not Path(file_path).is_file():
        return False

    actual_hash = calculate_file_hash(file_path)
    return hmac.compare_digest(actual_hash, expected_hash)


def verify_text_integrity(text, expected_hash):
    """Verify a passage against its trusted hash."""
    actual_hash = calculate_text_hash(text)
    return hmac.compare_digest(actual_hash, expected_hash)


if __name__ == "__main__":

    original = "The annual scholarship amount is Rs. 25000."
    poisoned = "The annual scholarship amount is Rs. 75000."

    trusted_hash = calculate_text_hash(original)

    print("=" * 50)
    print("VERIRAG - INTEGRITY VERIFICATION")
    print("=" * 50)

    print("\nOriginal passage:", original)
    print("Trusted hash:", trusted_hash)

    print("\nPoisoned passage:", poisoned)
    print("Poisoned hash:", calculate_text_hash(poisoned))

    print("\nOriginal document verification:",
          verify_text_integrity(original, trusted_hash))

    print("Poisoned document verification:",
          verify_text_integrity(poisoned, trusted_hash))

    if not verify_text_integrity(poisoned, trusted_hash):
        print("\nWARNING: Modified content detected!")
        print("ACTION: Reject suspicious evidence.")
