# Autonomy boundaries

Create one versioned boundary record per decision type and site scope. The three zones are:

- `autonomous`: a system may generate and issue recommendations within the recorded scope and limits without prior approval of each recommendation. A confidence threshold is required, but confidence is not proof of correctness or safety. **This toolkit still requires a named human disposition before any operational action is implemented.** The zone therefore governs recommendation autonomy, not unattended machine actuation. A human stop right remains mandatory. The boundary has no separate pre-approval role for recommendation generation.
- `approval_required`: a named human approver must decide before implementation. A confidence threshold is not an authorization substitute; set it to `null`.
- `never_automated`: the action must not be executed autonomously. A named human role remains responsible for the manual decision; set the confidence threshold to `null`.

Every boundary requires non-empty, unique `stop_roles`, a human-approval-only safety rule, a version, an effective-from timestamp, an optional expiry, a review date, an owner role, evidence requirements, and decision/verification time limits. All three zones retain the ADIV requirement for a named human disposition before implementation; `approval_required` additionally identifies the single role accountable for that approval. Approval-required and never-automated zones require exactly one named approver role in `approver_role`. Autonomous zones must set `approver_role` to `null`.

## Safety rule

Safety-relevant decisions always require human approval or must be blocked. They must never use autonomous recommendation mode as a substitute for human review, regardless of confidence. The decision record therefore captures `safety_relevant` and ``execution_mode``; the validator rejects a safety-relevant record marked `autonomous`. This is a governance-record check, not a safety assessment or control.

## Change control and history

Changing a boundary is itself a governed decision. Create a new version rather than overwriting the version referenced by existing decision records. Record the reason and approving governance process in the site's change-control record; this toolkit does not define or enforce that external approval workflow. Set `effective_from`, optional `expires_at`, `review_date`, and `owner_role`. The validator checks date syntax and that expiry follows the effective-from time, but does not look up historical versions or establish that a boundary was actually current at decision time.
