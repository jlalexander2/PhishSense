# v0.9.1 release-readiness and authorization record

Prepared December 11, 2026. **Released version and VERSION remain 0.9.0.**
This is supplemental post-Milestone 9 work, not Milestone 10. The existing
nine-milestone roadmap and historical release notes are preserved. No staging,
commit, push, tag, deployment, production access or migration has occurred here.

## Acceptance and validation

| Evidence | Current status |
|---|---|
| All six UI refinement phases | User visually approved; designs preserved |
| Session persistence | User explicitly accepted all 18 manual checks across experimental/control accounts |
| Automated regression | 315 distinct passes across controlled runs: 231 offline / 84 DB; no remaining blocked/unexecuted cases |
| Final recorded offline check | 231 passed; 84 DB cases deliberately deselected; native connections prohibited |
| Both real-browser workflows | Passed; logout/login at five responses, same session completed, correct metrics/rewards/condition behavior |
| Axe browser checks | 37 screen instances, zero reported violations, six incomplete contrast instances preserved in original reports |
| Targeted contrast follow-up | Six states, 240 samples, all passed; minimum 5.65:1; zero external requests |
| Manual accessibility | Individual checks still pending; see UI_ACCESSIBILITY_REVIEW.md |
| Schema cleanup checkpoint | 90 regression-owned schemas and automated-browser schema independently absent; older reviews preserved |
| Intermittent connection refusal | Root cause unresolved; clean continuation is evidence, not a claimed fix |

No tests were repeated simply to refresh release documentation. Targeted contrast
measurements are not additional pytest cases. Earlier display-expectation failures
and the connection-blocked checkpoint are retained chronologically, superseded by
recorded passes. The private contrast fixture needed complete reward fields before
its selectors matched; no application code/design changes were needed.

## Security, privacy and scope review

The application diff contains the approved presentation helpers/error rendering,
training progress arguments and the accepted unified session-entry correction.
GET/POST entry paths serialize on the authenticated user's row; saved plans and
responses remain authoritative. Existing ownership predicates, CSRF checks,
password validation/hashing, session clearing, response evaluation and replay
protections remain. Styling does not add outbound assets, scripts or dependencies.
Templates retain escaped inert email/link/attachment rendering. Error presentation
does not disclose native database errors or submitted credentials.

`adaptive.py`, `gamification.py`, `performance.py`, `database.py`, `participants.py`,
`schema.sql` and the approved scenario JSONL have no local changes. The dashboard
memory optimization, performance report and original committed IEEE figures remain
intact. No historical records were merged, deleted or repaired. No new migration
or change to research assignment, schedules, thresholds, scenario provenance,
matched-pair controls or scoring is included.

Candidate files were inspected for unexpected content, configured database URLs/
secret key, known private synthetic credential values, private-key blocks and
credential-bearing URI patterns. No actual matches were found. The exact example
URI in `.env.example` was manually verified as a placeholder, not a live endpoint.
The release documentation replaces machine-specific credential filenames with
generic private-state instructions. Raw diagnostics, state JSON, screenshots,
password files, databases and real `.env` files are outside the proposed scope.
These checks are scoped review evidence, not a universal security certification.

## Approved inclusion/exclusion decisions

- **Include `.env.example`:** only documents existing `PHISHSENSE_HTTPS=false`
  for local HTTP. Application behavior already supports this setting. HTTPS
  deployment must enable Secure cookies. No secret values are present.
- **Exclude `performance_evidence/`:** both local PNGs are byte-identical to
  committed IEEE figures (`november-dashboard-optimization.png` and
  `optimization_retained_memory_and_rss_comparison.png`). Preserve originals and
  leave local duplicates untouched/uncommitted; no new performance claim is added.
- Include reusable synthetic TEST preparation/verifier source, not its generated
  accounts, credential files, private measurements or test schemas.
- Include draft release notes and current evidence summaries. Keep historical
  milestone/release checkpoints unchanged; current checkpoint notes supersede
  earlier pending statuses without erasing the incident history.

## Remaining gates and limitations

1. Explicit release authorization is still required. Only then update VERSION and
   applicable current-release references to 0.9.1, perform final consistency checks,
   and stage an explicit reviewed file list. No tag/publication is authorized now.
2. Complete or explicitly disposition the five human accessibility categories in
   UI_ACCESSIBILITY_REVIEW.md. VoiceOver audible/active, visual approval and
   persistence acceptance do not establish full accessibility compliance.
3. The manual TEST review schema was intentionally retained, and no shutdown or
   post-manual cleanup is claimed. Before retiring it, stop its server and use the
   guarded owned-state cleanup plus independent inventory. Preserve unrelated
   review schemas. This is TEST housekeeping, not a production migration.
4. Intermittent refusal remains an infrastructure risk with unproven origin. The
   continuation measured 1,490 successful connections/closures across 35 processes,
   no failures, bounded high-water three and zero active at exits. Compare provider
   logs with the documented failure window; no retries/pooling/TLS changes added.
5. Existing duplicate historical sessions remain, by design. The application
   serializes its creation routes; administrative SQL can still insert duplicates.
6. Production migrations 006/007 (where pending), corpus/protocol activation,
   deployment hardening and final research administration require separate review
   and explicit authorization. This patch adds no migration and does not certify
   production research readiness. No new formal milestone is introduced.

There is no known outstanding functional regression in the tested correction.
Release authorization and the explicitly pending verification/housekeeping items
above must not be represented as already completed.

## Proposed commit contents

The following is an explicit proposal only. No files have been staged. VERSION
is intentionally absent because its update is not yet authorized.

**56 proposed files.**

### Application code (1)

- `app.py`

### Configuration example (1)

- `.env.example`

### Templates (17)

- `templates/analytics_base.html`
- `templates/dashboard.html`
- `templates/email_content.html`
- `templates/gamification.html`
- `templates/history.html`
- `templates/home.html`
- `templates/inbox.html`
- `templates/learner_navigation.html`
- `templates/login.html`
- `templates/mail_sidebar.html`
- `templates/mistakes.html`
- `templates/register.html`
- `templates/results.html`
- `templates/system_notice.html`
- `templates/training.html`
- `templates/training_feedback.html`
- `templates/ui_icons.html`

### Stylesheets (6)

- `static/analytics.css`
- `static/auth.css`
- `static/feedback.css`
- `static/learner.css`
- `static/mail.css`
- `static/system.css`

### Verification and synthetic TEST tooling (7)

- `scripts/milestone9_browser_worker.py`
- `scripts/prepare_session_resume_review.py`
- `scripts/prepare_ui_phase4_review.py`
- `scripts/verify_milestone9_browser.py`
- `scripts/verify_ui_refinement_phase1.py`
- `scripts/verify_ui_refinement_phase4.py`
- `scripts/verify_ui_refinement_phase5.py`

### Automated tests (9)

- `tests/test_gamification.py`
- `tests/test_milestone6.py`
- `tests/test_session_persistence.py`
- `tests/test_ui_refinement_analytics.py`
- `tests/test_ui_refinement_dashboard.py`
- `tests/test_ui_refinement_feedback.py`
- `tests/test_ui_refinement_login.py`
- `tests/test_ui_refinement_mail.py`
- `tests/test_ui_refinement_system.py`

### Documentation and proposed release notes (15)

- `CHANGELOG.md`
- `DATABASE_CONNECTION_INVESTIGATION.md`
- `DUPLICATE_UNFINISHED_SESSIONS.md`
- `README.md`
- `SESSION_PERSISTENCE_CORRECTION.md`
- `TESTING.md`
- `UI_ACCESSIBILITY_REVIEW.md`
- `UI_REFINEMENT_PHASE1.md`
- `UI_REFINEMENT_PHASE2.md`
- `UI_REFINEMENT_PHASE3.md`
- `UI_REFINEMENT_PHASE4.md`
- `UI_REFINEMENT_PHASE5.md`
- `UI_REFINEMENT_PHASE6.md`
- `V091_RELEASE_READINESS.md`
- `releases/v0.9.1.md`

Scenario-data changes: **none**. Excluded local changes: the two duplicate PNGs under `performance_evidence/`.

Suggested future commit message (not executed):

`Refine learner UI and fix session persistence (v0.9.1)`

## Final preparation checks

Completed without rerunning the accepted regression suite: Python AST syntax,
Git whitespace check, explicit 56-file scope comparison, local Markdown-link
validation, configured/private credential and secret-pattern scans, duplicate-PNG
byte comparison, unchanged research/performance-module checks, unchanged historical
changelog/milestone/release/IEEE evidence checks, VERSION 0.9.0 and empty staging
index. No current executable source changed during this release-preparation step;
changes made here are documentation only. The approved pre-existing `.env.example`
addition is included in the proposal. No production connection was attempted.


## Source-release authorization — December 11, 2026

The user approved the 56-file scope and explicitly authorized updating VERSION,
committing, annotating v0.9.1 and pushing the source release. VERSION is now 0.9.1.
The earlier preparation checkpoints above remain historical: their pending release
authorization and 0.9.0 statements describe that earlier state. **Approved release
scope is 57 files: the original 56 listed above plus `VERSION`.** No other file is
added. Human accessibility checks, the unresolved refusal root cause and retained
TEST review environment remain accurately documented. No production access,
deployment or migration is authorized or performed. All nine formal milestones
remain unchanged. The source release does not claim full WCAG compliance or
complete research readiness.

Final authorized release checks: **231 offline tests passed, 84 DB cases deliberately
deselected, 1.45 s**, with native database connections prohibited. The accepted
84-case database evidence was not rerun. Exact 57-file scope, Python syntax,
whitespace, local documentation links, configured/private credential scan and
unchanged research/history checks passed. The TEST review server remained listening
on loopback port 5010; its schema and data were not cleaned up or modified. The
remote main matched the v0.9.0 baseline, and no v0.9.1 tag existed at preflight.
