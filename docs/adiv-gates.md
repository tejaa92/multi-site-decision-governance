# ADIV gates

ADIV = Authority, Disposition, Implementation, Verification. Each gate is evaluated on one decision record, not inferred from a project stage.

## Record states and gate outcomes

A record can be structurally valid while a gate has failed or remains pending. The validator checks both schema shape and cross-field governance rules; it does not convert a failed gate into a successful decision. Failed, blocked, deferred, and incomplete records must remain visible for review.

- **Authority:** record the proposer, boundary ID and version, scope, time of check, whether the proposer/action was permitted, safety relevance, execution mode, and evidence references. `execution_mode` is `autonomous_recommendation`, `human_approval`, or `blocked`; the first permits automated recommendation generation only, never unattended implementation. A failed Authority gate is still a valid audit record. It must not be represented as an accepted or modified recommendation.
- **Disposition:** a named human role accepts, rejects, modifies, defers, or escalates, with a reason and decision timestamp. For acceptance or modification, record the final human-authorized `decided_action` separately from the original recommendation and from `implementation.action_taken`. Record the approval deadline. Expiry escalates to a human; it never auto-approves.
- **Implementation:** record status, action taken, implementing role, and timestamp. Compare `action_taken` with `decided_action`. If they differ, record a deviation; never silently substitute an action. A completed implementation requires an accepted or modified disposition.
- **Verification:** record expected and observed outcomes, verifier role, timestamp, result (`pass`, `fail`, or `reopened`), corrective action when verification fails, and whether the record is closed. A record may close only after implementation is completed and verification passes.

## Time and evidence

Timestamps use ISO 8601 date-time with an explicit UTC offset (for example, `2026-12-16T08:15:00Z`). Boundary records carry a version, effective-from timestamp, optional expiry, and review date. Decision records retain the boundary version checked at Authority so a later boundary edit does not rewrite history.

The validator checks timestamp syntax and selected ordering/consistency rules. It does not independently verify clock accuracy, evidence contents, identity, or whether the referenced boundary was genuinely in force. Those checks remain part of the site's governance process.

A recommendation is not complete when it is issued. It is complete only when the Authority, Disposition, Implementation, and Verification evidence supports closure.
