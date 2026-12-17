# Decision rights

Fill `templates/decision-rights-table.csv` for each decision type and site scope. The `may_approve` column must identify exactly one accountable human role for approval-required decisions. `may_stop` is a separate right: identify the roles that can halt or suspend the action at any point, including in the autonomous zone. A stop role may also hold another role, but stop authority must be explicit and must not depend on being the approver.

Rules:

- Name one approving role; do not use a committee, team, or distribution list as a substitute for one accountable role.
- Name one or more stop roles separately. A stop is not an approval and cannot be removed by an autonomy boundary.
- Define the approval time limit and the human escalation target. Expiry escalates; it never auto-approves.
- Define evidence required before disposition, not retrospectively.
- Keep the decision record, boundary ID/version, disposition, decided action, implementation evidence, and verification result together.
- For autonomous decisions, record the accountable boundary owner and stop roles; do not invent an approval step that the autonomy zone does not require. Safety-relevant decisions remain human-approved.

The CSV is a planning template, not a machine-enforced role directory. The validator checks the role and boundary fields in JSON records; it cannot verify a person's identity, organizational authority, or whether a role assignment is current.
