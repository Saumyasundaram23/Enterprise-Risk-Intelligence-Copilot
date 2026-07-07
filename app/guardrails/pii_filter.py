import re

PII_PATTERNS = [
    (re.compile(r'\b\d{3}[-.]?\d{2}[-.]?\d{4}\b'), "[SSN_REDACTED]"),
    (re.compile(r'\b\d{16}\b'), "[CCN_REDACTED]"),
    (re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'), "[EMAIL_REDACTED]"),
    (re.compile(r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b'), "[PHONE_REDACTED]"),
]


def filter_pii(text: str) -> tuple[str, list[str]]:
    found = []
    filtered = text
    for pattern, replacement in PII_PATTERNS:
        matches = pattern.findall(filtered)
        if matches:
            found.append(pattern.pattern)
            filtered = pattern.sub(replacement, filtered)
    return filtered, found


def scan_document_for_pii(content: str) -> dict:
    _, found = filter_pii(content)
    return {
        "pii_detected": len(found) > 0,
        "pii_types": found,
        "safe_for_indexing": len(found) == 0,
    }
