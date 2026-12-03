import re
import unicodedata


PATTERNS = [
    (
        re.compile(
            r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
        ),
        "[EMAIL_REDACTED]",
    ),
    (
        re.compile(
            r"\b(?:password|pin|otp)\s*(?:is|:|=)\s*\S+",
            re.IGNORECASE,
        ),
        "[SECRET_REDACTED]",
    ),
    (
        re.compile(r"(?<!\d)(?:\d[ -]?){9,18}\d(?!\d)"),
        "[NUMBER_REDACTED]",
    ),
    (
        re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b", re.IGNORECASE),
        "[PAN_REDACTED]",
    ),
    (
        re.compile(r"\b\d{4,8}\b"),
        "[NUMBER_REDACTED]",
    ),
]


def redact(text):
    result = unicodedata.normalize("NFKC", text)

    for pattern, replacement in PATTERNS:
        result = pattern.sub(replacement, result)

    return result
