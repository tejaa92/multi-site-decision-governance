# Multi-Site Decision Governance

A small, practical toolkit for governing operational recommendations across multiple manufacturing sites: who may propose, who must approve, who can stop, and how every decision is recorded and verified.

## Why this exists

Plants are adding systems that recommend actions: schedule changes, maintenance calls, quality holds, material moves. The recommendation is the easy part. The hard part is governance. When a recommendation crosses sites, shifts, and systems, four questions decide whether it helps or hurts:

1. Was it made by someone or something allowed to make it?
2. Did a named human role actually decide?
3. Was the decided action the action taken?
4. Did anyone check the result?

This toolkit turns those four questions into records a team can keep, review, and improve.

## The ADIV gates

Every governed decision passes four gates on a single record:

- Authority: the proposer, human or system, was allowed to propose this decision type, at this scope, under a current autonomy boundary.
- Disposition: a named human role accepted, rejected, modified, or deferred the recommendation, inside the time limit, with a reason.
- Implementation: the decided action was carried out as decided, or the deviation was recorded.
- Verification: the observed outcome was checked against the expected outcome, and the record was closed or reopened.

A recommendation is not done when it is issued. It is done when all four gates pass.

## What is in here

- docs/adiv-gates.md: the four gates, with entry and exit evidence for each.
- docs/decision-rights.md: how to build a decision-rights table with one approver, a separate stop right, and a time limit that escalates instead of auto-approving.
- docs/escalation-triggers.md: trigger patterns for low confidence, high impact, repeated recommendations, missing evidence, expired approvals, and conflicting recommendations.
- docs/autonomy-boundaries.md: three zones, autonomous, approval required, and never automated, and how a boundary is set and reviewed.
- schema/: JSON Schemas for an autonomy boundary record and an ADIV decision record.
- templates/: blank decision-rights and escalation log templates.
- examples/: worked examples. Every example is synthetic. The plants, products, and numbers are invented and are not drawn from any real operation.
- tools/validate.py: a small validator, standard library only, that checks boundary and decision records against the schemas.

## Three rules that do not bend

1. Autonomy never removes the human stop. Every boundary names roles that can halt the action at any point.
2. A time limit expiry escalates to a human. It never auto-approves.
3. Safety-relevant decisions always go to a human. There is no confidence threshold for safety.

## What this is not

This toolkit is not a safety system, not a control system, and not a substitute for site safety, quality, or regulatory procedures. It does not connect to any plant system and it does not issue commands. It is a governance record-keeping method that sits beside the systems a site already runs.

## Using it

Start with one decision type at one site. Fill one row of the decision-rights table. Write one autonomy boundary record and validate it:

    python tools/validate.py examples/synthetic-plant-b-autonomy-boundary.json

Run it for a month. Review the records that failed a gate. Those records are the value.

## Reporting adoption

If your organisation uses the gates, the table, or the schema in real decisions, an adoption report through the issue template is welcome. Downloads and stars are interest. Adoption is real use over time, and that distinction matters here.

## Contributing

Contributions are welcome. Please never include real operational data, site names, or internal documents in issues or pull requests. Synthetic examples only.

## Author and disclosure

Written by Surya Teja Chayanam, a practitioner working on enterprise-to-operations integration and multi-site governance in heavy manufacturing. Drafting assistance from AI tools was used in preparing this repository. The method, examples, and final text are the author's responsibility. Views are the author's own and do not represent any employer, client, or standards body.

## Licence

Apache License 2.0. See the LICENSE file. Copyright 2026 Surya Teja Chayanam.
