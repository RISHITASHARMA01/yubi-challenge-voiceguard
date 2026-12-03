from .schemas import Decision, Severity


PRIORITY = {
    Decision.PASS: 0,
    Decision.FLAG: 1,
    Decision.REVIEW: 2,
    Decision.BLOCK: 3,
}


def make_decision(violations, config):

    if not violations:
        return Decision.PASS

    decision = Decision.PASS

    for violation in violations:

        if violation.severity == Severity.CRITICAL:
            return Decision.BLOCK

        action = config.get(
            violation.policy_id
        ).action

        if PRIORITY[action] > PRIORITY[decision]:
            decision = action

    return decision
