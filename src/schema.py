
import re


REQUIRED_FIELDS = {
    "document_id": str,
    "chunk_id": str,
    "source": str,
    "page": int,
    "text": str,
    "sha256": str
}


def validate_passage(passage):

    errors = []

    if not isinstance(passage, dict):
        return {
            "valid": False,
            "errors": ["Passage must be a dictionary"]
        }

    for field, expected_type in REQUIRED_FIELDS.items():

        if field not in passage:
            errors.append(f"Missing field: {field}")
            continue

        value = passage[field]

        if type(value) is not expected_type:
            errors.append(f"Invalid type: {field}")
            continue

        if isinstance(value, str) and not value.strip():
            errors.append(f"Empty field: {field}")

    if type(passage.get("page")) is int:
        if passage["page"] < 1:
            errors.append("Invalid page number")

    sha256 = passage.get("sha256")

    if isinstance(sha256, str):
        if not re.fullmatch(r"[a-fA-F0-9]{64}", sha256):
            errors.append("Invalid SHA-256 format")

    return {
        "valid": len(errors) == 0,
        "errors": errors
    }


if __name__ == "__main__":

    from src.integrity import calculate_text_hash

    text = "Sample trusted passage"

    passage = {
        "document_id": "DOC001",
        "chunk_id": "DOC001_CHUNK001",
        "source": "official_source",
        "page": 1,
        "text": text,
        "sha256": calculate_text_hash(text)
    }

    print("Valid passage:")
    print(validate_passage(passage))

    print("\nInvalid passage:")
    print(validate_passage({
        "text": "Incomplete passage"
    }))
