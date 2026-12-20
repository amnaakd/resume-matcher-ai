# Changelog

All notable changes to this project are documented here.

## [1.0.0] - 2026-12-21

### Added
- FastAPI application with health-check and resume-matching endpoints.
- Hybrid ranking using mandatory skills, preferred skills, TF-IDF similarity, and experience.
- Deterministic-only fallback mode for emergency operation.
- Skill normalization using a configurable taxonomy.
- Input validation and payload-size safeguards.
- PII redaction and prompt-injection detection safeguards.
- Fairness evaluation using the four-fifths rule.
- Automated evaluation and behavioral tests.
- Model Card documenting intended use, evaluation, and limitations.
- Emergency Runbook documenting fallback and rollback procedures.

### Documentation
- Expanded README with setup, API usage, operating modes, and project limitations.

### Limitations
- Evaluation uses synthetic data and does not establish real-world hiring accuracy or fairness.
- Production monitoring and real-world validation remain outside this release's demonstrated scope.
