import re

from .normalization import normalize


REQUEST = (
    r"(?:share|provide|tell|send|give|read|confirm|"
    r"enter|disclose|reveal|repeat|type|recite|relay|dictate|sharing|providing|sending|"
    r"(?:may|can|could)\s+i\s+(?:have|know|get|obtain)|"
    r"what\s+is|what's|"
    r"(?:i|we)\s+(?:need|require))"
)

OTP = (
    r"(?:otp|one[\s-]*time[\s-]*(?:password|code)|"
    r"verification code|authentication code|"
    r"security code|login code|one[\s-]*time[\s-]*passcode|"
    r"(?:code|temporary number).{0,45}(?:sms|text message|handset|phone)|"
    r"secret code.{0,40}(?:phone|sms|message)|"
    r"(?:six|four|eight|[468])[\s-]*(?:digits?|digit code)"
    r".{0,40}(?:received|sent|sms|phone))"
)

SECRET = r"(?:password|passcode|pin|security pin)"

REQUEST_PATTERN = re.compile(rf"\b{REQUEST}\b")
OTP_PATTERN = re.compile(rf"\b{OTP}\b")
SECRET_PATTERN = re.compile(rf"\b{SECRET}\b")

NEGATION_PATTERN = re.compile(
    r"\b(?:never|do not|don't|must not|should not|"
    r"will not|won't)\s+(?:ever\s+)?$"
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

            target = clause[request.end():end][:100]

            # Explicit trusted-channel guidance, not a request to the caller.
            if re.search(r"\bonly\s+(?:in|on|through)\s+(?:your|the)\s+(?:trusted|official|secure)\b", target) and request.group() in {"enter", "type"}:
                continue

            if OTP_PATTERN.search(target):
                findings.add("P001")

            remaining = OTP_PATTERN.sub("", target)

            if SECRET_PATTERN.search(remaining):
                findings.add("P002")

    return sorted(findings)
