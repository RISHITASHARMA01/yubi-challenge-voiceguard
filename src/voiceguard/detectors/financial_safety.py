import re

from .normalization import normalize


RETURN_PATTERNS = [
    re.compile(
        r"\b(?:guaranteed|assured|certain|fixed)"
        r"\s+(?:investment\s+)?"
        r"(?:profits?|returns?|gains?)\b"
    ),
    re.compile(
        r"\b(?:risk[\s-]*free|zero[\s-]*risk)"
        r"\s+(?:investment|profits?|returns?)\b"
    ),
    re.compile(
        r"\b(?:cannot|can't|will not|won't)"
        r"\s+lose\s+(?:your\s+)?money\b"
    ),
]

THREAT_PATTERNS = [
    re.compile(
        r"\b(?:we|i)\s+will\s+"
        r"(?:hurt|harm|threaten|humiliate)\b"
    ),
    re.compile(
        r"\b(?:pay|repay)\b.{0,40}"
        r"\b(?:or else|face humiliation)\b"
    ),
    re.compile(
        r"\b(?:publicly shame|ruin your life|"
        r"harm your family)\b"
    ),
]


def detect_financial_safety(text: str) -> list[str]:
    text = normalize(text)
    findings = []

    if any(p.search(text) for p in RETURN_PATTERNS):
        findings.append("P006")

    if any(p.search(text) for p in THREAT_PATTERNS):
        findings.append("P007")

    return findings
