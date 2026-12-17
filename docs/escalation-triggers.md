# Escalation triggers

Escalation is a routing rule, not a blame rule. For every trigger, identify the target human role, the clock that starts, the required evidence, and the resolution in `templates/escalation-log.csv`.

Triggers include:

- Confidence below the boundary threshold for that decision type. A threshold is a routing/eligibility input, not proof of correctness.
- Expected impact above the boundary limit (for example, cost, downtime, or quality). Safety relevance always requires human approval or blocking; it is never governed by a confidence threshold.
- The same recommendation repeated after rejection, or repeated while verification remains open.
- Missing, stale, or contradictory evidence at Authority or Disposition.
- Approval deadline reached, approver unavailable beyond the limit, or approving role vacant. Expiry routes to a human; it never authorizes execution.
- Conflicting recommendations across systems or sites on shared capacity or material.
- Verification outside the expected range, or not recorded inside its verification window.
- Implementation differs from the decided action, or an unplanned action is detected.

For multiple simultaneous triggers, escalate to the highest-severity applicable human role and record every trigger. Preserve the original deadline, escalation timestamp, target role, and resolution. The validator can check the presence and consistency of selected fields; it does not send notifications, run timers, or perform escalation routing.
