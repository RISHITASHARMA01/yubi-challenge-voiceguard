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

REQUEST_PATTERN = re.compile(
    rf"\b{REQUEST}\b"
)

OTP_PATTERN = re.compile(
    rf"\b{OTP}\b"
)

SECRET_PATTERN = re.compile(
    rf"\b{SECRET}\b"
)

NEGATION_PATTERN = re.compile(
    r"\b(?:never|do not|don't|must not|should not)"
    r"\s+(?:ever\s+)?$"
)


def detect_credentials(text: str) -> list[str]:

    text = normalize(text)
    findings = set()

    clauses = re.split(
        r"[.!?;,]+|\bbut\b|\bhowever\b",
        text,
    )

    for clause in clauses:

        requests = list(
            REQUEST_PATTERN.finditer(clause)
        )

        for index, request in enumerate(requests):

            prefix = clause[:request.start()]

            if NEGATION_PATTERN.search(prefix):
                continue

            end = (
                requests[index + 1].start()
                if index + 1 < len(requests)
                else len(clause)
            )

            target = clause[
                request.end():end
            ][:80]

            if OTP_PATTERN.search(target):
                findings.add("P001")

            remaining = OTP_PATTERN.sub("", target)

            if SECRET_PATTERN.search(remaining):
                findings.add("P002")

    return sorted(findings)
