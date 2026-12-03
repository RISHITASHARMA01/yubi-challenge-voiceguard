from .schemas import Severity


WEIGHTS = {
    Severity.LOW: 0.10,
    Severity.MEDIUM: 0.35,
    Severity.HIGH: 0.70,
    Severity.CRITICAL: 1.00,
}


def calculate_risk(violations):
    remaining = 1.0
    seen = set()

    for violation in violations:
        key = (violation.policy_id, violation.event_id)

        if key in seen:
            continue

        seen.add(key)
        remaining *= 1.0 - WEIGHTS[violation.severity]

    return round(100 * (1.0 - remaining))
