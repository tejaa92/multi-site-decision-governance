# Changelog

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
