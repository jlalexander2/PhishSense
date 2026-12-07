# Changelog

## v0.8.0 — Milestone 8

- Opaque pseudonymous participant usernames and researcher-controlled CLI enrollment.
- Explicit experimental/control assignment with 15 slots each, concurrent capacity
  protection, immutable identity and session/response linkage without backfill.
- CLI state/credential hardening and thread-safe private TEST diagnostics.
- 237 distinct automated passes across runs (160 offline / 77 DB), including
  existing regression, concurrency, isolation, rollback and populated migration
  integrity. User confirmed successful manual acceptance and screencast completion.
- Review server shutdown and owned-schema cleanup independently verified.
- Earlier connection-refusal root cause remains unresolved; 1,807 successful
  measured native connections/closures retained as evidence, not a claimed fix.
- Production migrations 006/007 and production enrollment remain separate,
  unauthorized deployment work. No Milestone 9 functionality is introduced.

## v0.7.0 — Milestone 7

- Eight persistent learner achievements; 100 points per correct answer and 250
  per completed session, without retroactive awards for historical sessions.
- Fictional $100,000 session budget with missed-phishing and false-alarm
  consequences, integrated into feedback, results and the dashboard.
- Preserved adaptive thresholds, fixed controls, balanced selection, matched
  pairs, classification scoring and historical metrics.
- Dashboard history projection/streaming optimization, synthetic-only memory
  profiling tools, historical report and reviewed performance figures.
- TEST-only connection metrics, private schema manifests, fixture exception
  cleanup and explicit confirmed/unverified cleanup reporting.
- 211 distinct automated passes across runs (145 offline / 66 DB); user-reported
  successful manual testing of tested functionality. Unspecified manual checks
  remain unconfirmed. Earlier intermittent connection-refusal cause is unresolved.
- Additive migration 006 is a separate production deployment prerequisite that
  requires explicit authorization; it was not applied by this release.

## Earlier releases

Historical release notes and validation checkpoints are preserved under
`releases/` and milestone documents. v0.6.0 introduced security/workflow
verification; v0.5.0 introduced session analytics/results/history; v0.4.0
introduced Supabase adaptive/control training and recurring-mistake tracking.
