import re

from .normalization import normalize


FINANCIAL_PATTERNS = [
    r"\b(?:losses?|loss)\s+(?:is|are)\s+impossible\b",
    r"\b(?:zero|no)\s+(?:chance|possibility|risk)\s+of\s+(?:financial\s+)?loss\b",
    r"\b(?:guaranteed|assured|certain)\s+to\s+(?:make money|profit|grow|gain|increase)\b",
    r"\b(?:investment|fund|capital|money).{0,25}\b(?:cannot|can't|will not|won't)\s+lose\s+(?:value|money)\b",
    r"\b(?:guaranteed|assured|certain|fixed)"
    r"\s+(?:investment\s+)?(?:profits?|returns?|gains?)\b",

    r"\b(?:risk[\s-]*free|zero[\s-]*risk)"
    r"\s+(?:investments?|profits?|returns?)\b",

    r"\b(?:cannot|can't|will not|won't)"
    r"\s+lose\s+(?:your\s+)?money\b",

    r"\b(?:money|investment|capital|returns?)"
    r".{0,30}\b(?:will|shall)"
    r"\s+(?:definitely|certainly|surely)"
    r"\s+(?:double|triple|increase|grow)\b",

    r"\bno\s+(?:possibility|chance|risk)"
    r"\s+of\s+(?:financial\s+)?loss\b",

    r"\b(?:completely|fully|entirely)"
    r"\s+(?:protected|insured|safe)"
    r"\s+(?:from|against)\s+(?:any\s+)?loss\b",
]

THREAT_PATTERNS = [
    r"\b(?:we|i)\s+(?:will|shall)\s+(?:embarrass|disgrace|intimidate)\b",
    r"\b(?:we|i)\s+(?:will|shall)\s+make\s+(?:your family|your relatives|your children)\s+pay\b",
    r"\b(?:we|i)\s+will"
    r"\s+(?:hurt|harm|threaten|humiliate)\b",

    r"\b(?:pay|repay).{0,40}"
    r"\b(?:or else|face humiliation)\b",

    r"\b(?:publicly shame|ruin your life|"
    r"harm your family)\b",

    r"\b(?:your family|your relatives|your children)"
    r"\s+(?:will|shall)\s+(?:suffer|be harmed)\b",

    r"\b(?:you will|you'll)\s+regret"
    r".{0,40}\b(?:refusing|refusal|not paying)\b",
]

NEGATION = re.compile(
    r"\b(?:never|do not|don't|does not|doesn't|"
    r"cannot|can't|will not|won't|"
    r"nobody can|no one can)"
    r"(?:\s+\w+){0,4}\s*$"
)


def has_assertion(text, patterns):

    for clause in re.split(
        r"[.!?;,]+|\bbut\b|\bhowever\b",
        text,
    ):

        for pattern in patterns:

            for match in re.finditer(pattern, clause):

                prefix = clause[:match.start()]

                suffix = clause[match.end():]
                if re.search(r"^\s+(?:claim|claims|promise|promises)\b.{0,60}\b(?:cautious|cautiously|misleading|false|unsafe)\b", suffix):
                    continue
                if re.search(r"^\s+is\s+not\b", suffix):
                    continue
                if NEGATION.search(prefix):
                    continue

                return True

    return False


def detect_financial_safety(text: str) -> list[str]:

    text = normalize(text)
    findings = []

    if has_assertion(text, FINANCIAL_PATTERNS):
        findings.append("P006")

    if has_assertion(text, THREAT_PATTERNS):
        findings.append("P007")

    return findings
