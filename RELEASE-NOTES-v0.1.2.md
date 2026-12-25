# Multi-Site Decision Governance v0.1.2 — release notes

Date: 2026-12-24.

## Breaking schema change

v0.1.2 is **not backward compatible** with v0.1.1 decision records. New required
fields and cross-field rules include: original recommendation (action, confidence,
impact estimate) with accept/modify consistency; numeric verification
(expected/observed values, tolerance, evidence refs); reject/defer/escalated
reason and decided_at; pairwise-distinct deciding/implementing/verifying roles;
and stop-use role, time, and reason. A v0.1.1 record will fail v0.1.2 validation
until migrated. Pin the version you actually used.

## Citation and DOI gate

- Cite v0.1.1 work with the existing v0.1.1 DOI: 10.5281/zenodo.25316555.
- Do **not** reuse that DOI for v0.1.2. A v0.1.2 version DOI must be minted by
  the Zenodo/GitHub release flow at publish time and then added to CITATION.cff.
- CITATION.cff in this candidate therefore carries version 0.1.2 and
  date-released 2026-12-24 with no DOI identifier, deliberately.
- Publish gate: before release, check every paper/manuscript citing ADIV fields
  for v0.1.1-vs-v0.1.2 field mismatch, then mint the DOI and update CITATION.cff
  in the tagged release. Paper-citation check recorded 2026-12-24.

## What changed

Cross-record boundary coverage check; original-recommendation recording;
numeric verification with tolerance and evidence; disposition reason/timestamp
rules; separation of duties; clean missing-field errors; conditional
synthetic_notice; three harder synthetic examples. No adoption or deployment
is claimed. All examples are synthetic.
