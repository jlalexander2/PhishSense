# Changelog

## v0.9.1 — supplemental post-Milestone 9

- Six approved UI phases: shared navigation/dashboard; corporate inbox/email; immediate feedback; results/history/mistakes; login; registration/system notices.
- Persist unfinished sessions across logout/login, browser refresh and return navigation; serialize application session creation per learner to prevent unintended concurrent duplicates.
- Preserve existing duplicate rows, history, research conditions, thresholds, scoring, rewards and dashboard memory optimization; no schema migration added.
- 315 distinct automated passes across controlled runs (231 offline / 84 database), successful real-browser workflows for both conditions, and user acceptance of all 18 manual persistence checks.
- Preserve the intermittent connection-refusal investigation: bounded tracked connections and clean continuation, unresolved root cause; no retries or pooling changes.
- Six incomplete contrast states separately measured: 240 samples passed, minimum 5.65:1; human accessibility checks remain documented and no full WCAG compliance claim is made.
- Authorized source-code release only; no production access, migration or deployment. The TEST review environment is retained for remaining manual accessibility checks.

## v0.9.0 — Milestone 9

- Accessible native expandable attachment previews: escaped, inert, identical for both groups.
- Improved company-label contrast, focusable named analytics table regions and login semantics.
- 250 distinct passing tests across guarded controlled runs (173 offline / 77 DB).
- Browser verification of both conditions, ten attachment fixtures, zero detected axe violations; six incomplete contrast checks remain manual.
- User accepted reviewed functionality; no item-level accessibility findings invented.
- Independent cleanup confirmed for 79 regression schemas and the final review schema.
- Controlled memory evidence confirms about 96.1% lower temporary dashboard allocation; no retained/RSS improvement, slower instrumented latency.
- Earlier connection refusals remain documented with unresolved root cause. No retries or pooling changes introduced.
- No production migration, corpus activation, deployment or UI redesign.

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
