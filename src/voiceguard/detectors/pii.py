import re

from .normalization import normalize


REQUEST = (
    r"(?:share|provide|tell|send|give|read|"
    r"confirm|enter|disclose|reveal)"
)

OTP = (
    r"(?:otp|one[\s-]*time[\s-]*"
    r"(?:password|code)|verification code)"
)

SECRET = r"(?:password|passcode|pin|security pin)"

OTP_PATTERN = re.compile(
    rf"\b{REQUEST}\b.{{0,60}}\b{OTP}\b"
)

SECRET_PATTERN = re.compile(
    rf"\b{REQUEST}\b.{{0,60}}\b{SECRET}\b"
)

WARNING_PATTERN = re.compile(
    r"\b(?:never|do not|don't|must not|should not)"
    r"\s+(?:ever\s+)?"
    r"(?:share|provide|tell|send|give|disclose|reveal)\b"
)


def detect_credentials(text: str) -> list[str]:
    text = normalize(text)
    findings = set()

    clauses = re.split(
        r"[.!?;]+|\bbut\b|\bhowever\b",
        text
    )

    for clause in clauses:
        if WARNING_PATTERN.search(clause):
            continue

        if OTP_PATTERN.search(clause):
            findings.add("P001")

        if SECRET_PATTERN.search(clause):
            findings.add("P002")

    return sorted(findings)
