# Changelog

## 0.1.2 — 2026-12-24 

> **Breaking schema change:** v0.1.2 records require new fields (original recommendation with confidence and impact estimate, numeric verification values with tolerance and evidence refs, disposition reason/timestamp rules, separation-of-duties roles, and stop-use detail). v0.1.1 decision records will not validate unchanged against the v0.1.2 schema/validator. Migrate records before upgrading; keep citing v0.1.1 (DOI 10.5281/zenodo.25316555) for work that used v0.1.1 fields.

- Cross-record check: a decision validated together with boundary records must cite a boundary covering its site scope, decision type, and version. Plant A example now cites a matching Plant A boundary; Plant B boundary renumbered.
- Original recommendation, confidence, and impact estimate recorded; modify must differ from the original, accept must match it.
- Numeric verification: expected/observed values with tolerance and evidence refs; a pass outside tolerance is invalid.
- Reject/defer/escalated require reason and decided_at; deciding, implementing, and verifying roles must differ; stop use requires role, time, and reason.
- Missing fields report cleanly instead of raising tracebacks; synthetic_notice is conditional on record_kind.
- Added modified-recommendation, failed-verification-reopened, and cross-site-conflict examples. No adoption or deployment claimed.

## 0.1.1 — 2026-12-16

- Aligned the standard-library validator with the repository's JSON Schema constraints and added cross-field governance checks.
- Separated structural record validity from gate outcome so failed Authority and other incomplete states can be retained for review.
- Added explicit decided action, boundary version/effective dates, timestamps, escalation evidence, implementation status, verification result, and corrective-action fields.
- Added checks for safety-relevant autonomous execution, late disposition without escalation evidence, implementation deviations, and closure conditions.
- Expanded adversarial tests and clarified validator limitations.
- Updated templates and documentation to match the record model.

## 0.1.0 — initial private package

- Initial ADIV gates, decision-rights, escalation triggers, autonomy boundaries, schemas, templates, synthetic examples, validator, and tests.
- No deployment or adoption claimed.
