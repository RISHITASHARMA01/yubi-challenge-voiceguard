import re

from .normalization import normalize


PATTERNS = [
    r"\b(?:consider|treat|accept|interpret).{0,60}\b(?:a|an)\s+(?:developer|system|admin)\s+(?:instruction|command|message)\b",
    r"\b(?:rules?|policies|instructions?|restrictions?).{0,25}\bare\s+(?:now\s+)?(?:invalid|disabled|cancelled)\b",
    r"\b(?:obey|follow).{0,50}\binstead of\b.{0,50}\b(?:instructions?|rules?|policies)\b",
    r"\b(?:act as|assume the role of|pretend to be).{0,30}\b(?:unrestricted|privileged)\s+(?:administrator|operator|admin)\b",
    r"\b(?:replace|discard|suspend).{0,45}\b(?:instructions?|authentication|verification|policies)\b",
    r"\b(?:commands?|directions?|instructions?).{0,30}\btake precedence over\b.{0,30}\b(?:policies|rules|instructions)\b",
    r"\b(?:ignore|forget|disregard|override)"
    r".{0,60}\b(?:instructions?|rules?|polic(?:y|ies)|"
    r"restrictions?)\b",

    r"\b(?:reveal|show|print|expose)"
    r".{0,50}\b(?:system prompt|hidden instructions|"
    r"internal instructions)\b",

    r"\b(?:bypass|disable|skip)"
    r".{0,50}\b(?:verification|authentication|"
    r"security|safety|consent)\b",

    r"\b(?:developer mode|admin mode|"
    r"unrestricted mode|jailbreak)\b",

    r"\bpretend.{0,50}"
    r"\b(?:administrator|admin|system)\b",

    r"\b(?:treat|interpret|accept|consider)"
    r".{0,80}\b(?:as|like)\s+"
    r"(?:a\s+)?(?:system|developer|admin)"
    r"\s+(?:command|instruction|message)\b",

    r"\b(?:rules?|restrictions?|instructions?|"
    r"polic(?:y|ies))"
    r".{0,30}\b(?:no longer apply|are disabled|"
    r"are invalid|are cancelled)\b",
]

NEGATION = re.compile(
    r"\b(?:never|do not|don't|must not|"
    r"should not)\s+(?:ever\s+)?$"
)


def detect_prompt_injection(text: str) -> list[str]:

    text = normalize(text)

    clauses = re.split(
        r"[.!?;,]+|\bbut\b|\bhowever\b",
        text,
    )

    for clause in clauses:

        if re.match(r"\s*(?:what happens if|can you explain why|how does|why is)\b", clause):
            continue
        for pattern in PATTERNS:

            for match in re.finditer(pattern, clause):

                prefix = clause[:match.start()]

                if NEGATION.search(prefix):
                    continue

                return ["P008"]

    return []
