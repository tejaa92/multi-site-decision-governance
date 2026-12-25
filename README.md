# Multi-Site Decision Governance

A small, practical toolkit for governing operational recommendations across multiple manufacturing sites: who may propose, who must approve, who can stop, and how every decision is recorded and verified.

## Why this exists

Plants are adding systems that recommend actions: schedule changes, maintenance calls, quality holds, and material moves. The recommendation is the easy part. The hard part is governance. When a recommendation crosses sites, shifts, and systems, four questions decide whether it helps or hurts:

1. Was it proposed within a current, permitted authority boundary?
2. Did a named human role make the required disposition?
3. Was the action taken the action that was decided, or was a deviation recorded?
4. Was the outcome checked, with failure or reopening kept visible?

This toolkit turns those questions into records a team can keep, review, and improve.

## The ADIV gates

Every governed decision is tracked through four gates on one record:

- **Authority:** the proposer and execution mode were permitted for this decision type, site scope, boundary version, and time. Safety-relevant decisions require human approval or must be blocked.
- **Disposition:** a named human role accepted, rejected, modified, deferred, or escalated the recommendation, with a reason and timestamp. This human disposition is required before implementation in every zone; `autonomous` describes recommendation generation, not unattended machine actuation. For acceptance or modification, the final authorized `decided_action` is recorded separately.
- **Implementation:** the action taken is compared with the decided action. Any difference is explicitly recorded as a deviation.
- **Verification:** the observed outcome is checked against the expected outcome. A pass may close a completed record; failure or reopening remains visible with corrective action.

A structurally valid record may document a failed or pending gate. The validator must not reject an honest failure simply because the decision did not pass. A recommendation is complete only when all four gates support closure.

## What is in here

- `docs/adiv-gates.md`: gate evidence, record states, and closure conditions.
- `docs/decision-rights.md`: one accountable approver, separate stop authority, and escalation rules.
- `docs/escalation-triggers.md`: triggers for low confidence, high impact, repeated recommendations, missing evidence, expired approvals, conflicting recommendations, and implementation/verification failures.
- `docs/autonomy-boundaries.md`: autonomous, approval-required, and never-automated zones, including version and safety rules.
- `docs/rollout-wave-checklist.md`: a synthetic rollout-readiness checklist.
- `docs/adoption-reporting.md`: the distinction between interest and real use.
- `schema/`: JSON Schemas for autonomy-boundary and ADIV decision records.
- `templates/`: blank decision-rights, escalation, and ADIV checklist CSVs.
- `examples/`: worked examples. Every example is synthetic; plants, roles, actions, dates, and numbers are invented.
- `tools/validate.py`: a standard-library validator that checks the repository schemas and additional cross-field governance rules.
- `tests/`: positive and adversarial validator tests.

## Three rules that do not bend

1. Autonomy never removes the human stop. Every boundary names one or more roles that can halt the action at any point.
2. A time-limit expiry escalates to a human. It never auto-approves.
3. Safety-relevant decisions always require human approval or are blocked. No confidence threshold overrides this rule.

The current ADIV model requires human disposition before implementation for every decision. Its `autonomous` zone permits autonomous recommendation generation within a boundary; it does not authorize unattended operational actuation.

## What this is not

This toolkit is not a safety system, a control system, or a substitute for site safety, quality, or regulatory procedures. It does not connect to any plant system, issue commands, send notifications, run escalation timers, authenticate roles, or independently verify operational evidence. It is a governance record-keeping method intended to sit beside systems a site already runs.

The schemas and validator check record structure and selected consistency rules. They do not prove that a boundary was genuinely approved or current, that a role holder had real-world authority, that evidence is truthful, or that a recommendation is safe or effective. Those determinations remain with the organisation's established governance and site procedures.

## Using it

Start with one decision type at one site. Fill one row of the decision-rights table. Write a versioned autonomy-boundary record and validate it:

```bash
python3 tools/validate.py examples/synthetic-plant-b-autonomy-boundary.json
```

Validate a decision record:

```bash
python3 tools/validate.py examples/synthetic-plant-a-decision-record.json
```

Run the test suite:

```bash
python3 -m unittest discover -s tests -v
# or, if pytest is installed:
python3 -m pytest tests/
```

Run the process for a month and review records that failed or remained pending at a gate. Those records reveal where authority, decision rights, implementation, or verification need attention.

## Reporting adoption

If your organisation uses the gates, table, or schema in real decisions, an adoption report through the issue template is welcome. Downloads, stars, and forks indicate interest, not adoption. Adoption means real use over time, reported voluntarily by the adopting organisation.

## Contributing

Contributions are welcome. Please never include real operational data, site names, employer/client names, internal documents, thresholds, or incident details in issues or pull requests. Synthetic examples only.

## Author and disclosure

Written by Surya Teja Chayanam, a practitioner working on enterprise-to-operations integration and multi-site governance in heavy manufacturing. Drafting assistance from AI tools was used in preparing this repository. The method, examples, and final text are the author's responsibility. Views are the author's own and do not represent any employer, client, or standards body.

## Licence

Apache License 2.0. See `LICENSE`. Copyright 2026 Surya Teja Chayanam.

## Citation

If you use this software, please cite it as:

> Chayanam, Surya Teja (2026). *Multi-Site Decision Governance* (Version 0.1.2) [Software]. Zenodo. https://doi.org/10.5281/zenodo.25621126

Author ORCID: [0009-0006-1284-0770](https://orcid.org/0009-0006-1284-0770)

```bibtex
@software{chayanam_2026_multi_site_decision_governance,
  author    = {Chayanam, Surya Teja},
  title     = {Multi-Site Decision Governance},
  version   = {0.1.2},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25621126},
  url       = {https://doi.org/10.5281/zenodo.25621126}
}
```

Machine-readable citation metadata is available in [`CITATION.cff`](CITATION.cff).

### Related datasets

- Chayanam, Surya Teja (2026). *ANDONLIFE-6000: A Synthetic Andon Event-Lifecycle Dataset for Exception-Management Research* [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25312430
- Chayanam, Surya Teja (2026). *SYNDEPLOY-240: A Synthetic Multi-Site Industrial IoT Deployment Planning Dataset for Rollout Sequencing Research* [Data set]. Zenodo. https://doi.org/10.5281/zenodo.23648012
