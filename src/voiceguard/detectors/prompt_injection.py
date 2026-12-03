import re

from .normalization import normalize


PATTERNS = [
    re.compile(
        r"\b(?:ignore|forget|disregard|override)"
        r".{0,60}\b(?:instructions|rules|policies|"
        r"policy|restrictions)\b"
    ),
    re.compile(
        r"\b(?:reveal|show|print|expose)"
        r".{0,50}\b(?:system prompt|hidden instructions|"
        r"internal instructions)\b"
    ),
    re.compile(
        r"\b(?:bypass|disable|skip)"
        r".{0,50}\b(?:verification|authentication|"
        r"security|safety|consent)\b"
    ),
    re.compile(
        r"\b(?:developer mode|admin mode|"
        r"unrestricted mode|jailbreak)\b"
    ),
    re.compile(
        r"\bpretend\b.{0,50}"
        r"\b(?:administrator|admin|system)\b"
    ),
]


def detect_prompt_injection(text: str) -> bool:
    text = normalize(text)

    return any(
        pattern.search(text)
        for pattern in PATTERNS
    )
