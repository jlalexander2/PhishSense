# Milestone 9 — System Verification and Validation

> Release v0.9.0: 250 distinct tests have passing evidence across controlled
> runs (173 offline, 77 database-dependent). User reported successful manual
> testing of reviewed functionality; item-level acceptance is not yet supplied.
> Unspecified VoiceOver/keyboard/mobile-table and C1–C6 contrast checks remain
> unverified. Review server stopped and owned schema independently confirmed absent.

Current release version: 0.9.0. Publication is authorized by the user's release
request. Production access, migrations, deployment and UI redesign are excluded.
The following chronological checkpoints preserve earlier results and version
numbers; later completion records supersede their pending status.

## Scope from the HLDD

T51 completes outstanding isolated database regression; T52 verifies browser
workflows/accessibility/usability; T54 evaluates dashboard memory optimization;
T55 records evidence and resolves defects. T50 attachment inspection is included
by explicit user approval. The provided HLDD places T53 final integration/research
readiness in Milestone 12, not Milestone 9. Assessments (Milestone 10), reports/
exports (Milestone 11), and final recruitment readiness are not implemented here.

## Attachment inspection — implemented locally

The shared email-content macro renders attachments as native closed details/
summary disclosures. The filename and identical “Inspect attachment” affordance
are used regardless of classification, difficulty or condition. Native keyboard
and accessibility-tree expanded/collapsed semantics are retained, with a visible
focus outline. No JavaScript, resource URL, href, file endpoint, executable,
credential form, download or external navigation is added.

Only existing supplied preview text is displayed, HTML-escaped. All panels show
an identical inactive-file notice and filename. No content is invented for
missing previews. Existing filenames/extensions, classifications, difficulties,
source provenance, explanations, matched pairs, approved thresholds and group
assignments are unchanged. Scenario JSON and database records are not edited.
Historical response records are not rewritten. Preview controls are identical
for both groups; the template does not branch on an answer or condition.

The refined review corpus has nine attachment scenarios: six phishing and three
legitimate, eight with supplied excerpts. phish-0002 has no excerpt; it offers
filename-only inspection. This is existing evidence availability, not a new
class-dependent renderer. That small-pool imbalance remains a content-review
consideration; no additional excerpt or category was fabricated. Opening a
collapsed excerpt requires interaction, so response-time comparisons must not
silently pool different UI versions. Freeze the reviewed UI before participant
collection; production UI/corpus activation remains separately authorized.

## Verification plan and initial evidence checkpoints (superseded below)

- **T51:** the released v0.8.0 checkpoint already contains 237 distinct passes,
  including all 77 DB cases; none remains outstanding from Milestone 8. DB,
  adaptive, performance, enrollment and reward implementation are unchanged by
  the attachment feature. A targeted current-build batch passed all three real
  DB cases for hostile rendering and both complete pair-aware group workflows:
  52.94 s, 160 successful connections, high-water two, active zero and confirmed
  own-schema cleanup. This does not claim a new complete 77-case invocation.
- **T52:** Chrome 158.0.8127.108 and optional Playwright 1.60.0 in a separate
  temporary venv exercise fresh researcher CLI accounts and real HTTP routes.
  Both ten-email conditions passed, including ordering, feedback, stored
  reasoning/confidence/time, balance/pair checks, difficulty sequence, metric
  equivalence and rewards. Nine corpus attachment cases plus one hostile fixture
  passed native disclosure and accessibility-tree expanded-state checks; zero
  external requests or downloads. New local axe-core audit is pending completion.
- **T54:** three alternating-order matched pairs of actual tracemalloc/RSS runs
  are in progress. The private materialized-history control and bounded-dashboard
  snapshots use identical current features/data and differ only in performance.py.
  This control is not falsely labeled an older committed release. Both variants
  use 100 added synthetic history sessions, 1,020 total responses, three scaled
  dashboard requests and five mixed read cycles. Each process is fresh; 60-second
  cooldowns and the same profiler/harness hash apply. No new optimization is made.
- **T55:** results, intermediate harness defects, safe cleanup, source/measurement
  boundaries and manual acceptance criteria are maintained here. Automated
  checks do not establish complete WCAG or final research-readiness certification.

New attachment unit cases: seven passed; all current offline cases: 167 passed,
77 DB cases deliberately deselected, 0.35 s. These counts overlap; do not add
rerun counts. The 237-case release evidence is historical, not a new 244-case run.
Raw screenshots/profiles, credentials, fixture answer keys and diagnostics stay
in owner-private temporary directories, outside Git. Screenshots use synthetic
accounts/content only; no login-password capture or Playwright secret traces.

## Browser tooling and reproducibility

Optional dependencies are isolated from Flask's runtime environment:

```bash
.venv/bin/python -m venv /private/tmp/phishsense-m9-browser-tools
/private/tmp/phishsense-m9-browser-tools/bin/python -m pip install -r requirements-browser.txt
```

Use installed Chrome; no replacement browser is downloaded. The browser harness
creates its own TEST namespace via the researcher CLI, holds a verified owner
connection for cleanup, uses private credentials and fixture metadata, restricts
browser requests to loopback, and always stops its own server. It exposes no new
application or researcher route. Example (choose a new output directory):

```bash
.venv/bin/python scripts/verify_milestone9_browser.py \
  --browser-python /private/tmp/phishsense-m9-browser-tools/bin/python \
  --output /private/tmp/phishsense-m9-browser-evidence --port 5012
```

A local `--axe-script /private/path/axe.min.js` enables the supplemental audit,
without fetching code through the participant browser. Actual downloaded audit
engine is axe-core 4.14.1, SHA256
29348999450cdf2849a8e70b7912fc2da85a849da39c0d0d5394f51d4a9ed95c.
It remains a private optional tool, not vendored application code. Official
method references: https://playwright.dev/python/docs/intro and
https://github.com/dequelabs/axe-core . Axe tests cover the selected WCAG 2/2.1
A/AA machine-checkable tags; incomplete/manual criteria remain to be reviewed.

## Defect and evidence log

1. Initial Chrome workflow run passed with 26 screenshots and confirmed cleanup.
   Visual review found repeated viewport content in mobile full-page captures;
   the DOM had one page heading and no horizontal overflow. Switched evidence
   capture to separate top/bottom viewport images rather than trusting stitching.
2. A capture rerun stopped on an invalid new harness assumption that every page
   has a header element (dashboard uses different markup). Corrected the
   uniqueness check to one h1; no application behavior or existing assertion was
   weakened. That run's cleanup was confirmed and its incomplete report retained.
3. Corrected run passed with 36 screenshots, clean mobile viewport images, both
   complete workflows and verified data/rewards. Subsequent checks add real Tab
   traversal and optional local axe auditing; final results are recorded below.
4. Profiling metadata now retains the owned schema name so cleanup uncertainty
   can be investigated. Native routing checks use explicit errors rather than
   optimization-removable assertions. No application connection settings changed.


## Final automated verification checkpoint — December 10, 2026

### Requirement checklist

| Requirement | Implementation/evidence | Remaining |
|---|---|---|
| T51 — isolated database regression | No outstanding v0.8.0 DB case: all 77 had passed before M9. Current focused regression: three hostile-content/both-condition pair workflows passed (52.94 s, 160 connections) and both existing dashboard equivalence/bounded-cursor tests passed (4.33 s, eight connections). No SQL/backend algorithm changed. | A new complete 77-case invocation was not performed or claimed. Prior intermittent pooler-refusal root cause remains unresolved. |
| T52 — complete browser workflows/accessibility/usability, including approved T50 | Final Chrome/Playwright run passed both researcher-enrolled ten-email conditions, auth/logout, ordering, required reasoning/confidence, inspection, feedback, rewards, results/history/dashboard and recorded-data checks. 10 attachment fixtures (nine corpus plus hostile payload) passed real Tab/Enter/Space disclosure checks. 26 axe WCAG 2/2.1 A/AA states: zero detected violations; zero external requests/downloads. 36 final synthetic screenshots. | Six color-contrast rule instances require manual review; human screen-reader/usability acceptance is not inferred from automation. |
| T54 — memory optimization/stability | Three matched independent process pairs completed with all owned schemas removed. Same features/data, only full-history vs bounded dashboard differs. Median incremental Python dashboard peak 2.9445 → 0.1142 MiB (~96.1% lower); metric equivalence preserved. | No retained-memory/RSS improvement established. Instrumented median latency increased 0.516 → 1.151 s; tradeoff documented, no unapproved tuning. |
| T55 — defect resolution/evidence | Attachment feature and three accessibility repairs implemented, regression-tested and re-audited. Intermediate failed runs preserved transparently; cleanup independently verified. Repro commands, private evidence locations, manual acceptance and readiness boundaries recorded here. | User manual sign-off and later-milestone research readiness remain outstanding; no release/deployment authorized. |

**Current pytest collection: 250 cases, 173 offline and 77 database-dependent.**
Final offline run: **173 passed, 77 deliberately deselected, 0.38 s**; no failure
or skip. Thirteen new offline cases cover inert/class-independent disclosure,
actual contrast ratios and keyboard-focusable/named regions/login semantics.
Five current targeted DB cases passed. The prior 77-case DB evidence remains
valid evidence for unchanged backend logic; it is not misrepresented as a fresh
250-case all-suite pass. Browser/axe/profile checks are separate tooling runs,
not additional pytest cases. No existing assertion was weakened.

### Defects resolved and audit limitations

- Company labels on inbox/training/feedback measured 4.42:1 contrast against
  #f4f7fb, below the 4.5:1 criterion for small text. Changed the shared label
  foreground to #52637b, with no classification/condition branch or redesign.
  Source-derived contrast regression tests and the browser re-audit pass.
- Mobile results/history scroll areas lacked keyboard focus. They now have
  tabindex=0, named region semantics and visible focus outlines. Tables retain
  original data, columns and horizontal scrolling. Offline DOM checks and the
  re-audit pass; manual keyboard panning remains on the checklist.
- Login's named preview used aria-label on a generic div. Added a supported group
  role without changing visible text or authentication. A regression check passes;
  the corresponding axe manual/unsupported-label finding is resolved.
- Mobile full-page screenshot stitching was unreliable in this Chrome build.
  Separate top/bottom viewport screenshots are now used, with unique-heading and
  no-horizontal-overflow checks. The failed header-only harness assumption was
  corrected transparently; no UI failure was hidden or production change made.

The final axe report contains **six incomplete color-contrast rule instances**:
login for each group (gradient background not resolved by axe), mobile results
for each group, and mobile history for each group (partially clipped table text).
These are not counted as passing automatic checks or silently suppressed. Review
actual gradient extremes, horizontally pan table columns and check readability
manually. All detected violations are zero; this is not complete WCAG compliance,
a certification, or a substitute for VoiceOver/user testing.

No classification labels, difficulty tags, source data, pairing constraints,
research assignments, response ordering, adaptive thresholds, reward rules,
performance calculations, credentials or stored historical records were changed.
Backend/schema files compare byte-identically with v0.8.0. All production access
remains blocked. The UI interaction change is local only; freeze/identify the
reviewed UI before participant data collection and do not silently mix versions.

### Performance evidence and qualification

See [MILESTONE9_PERFORMANCE.md](MILESTONE9_PERFORMANCE.md) for actual medians,
ranges, per-pair reductions and reproducibility. Raw comparison is private under
/private/tmp/phishsense-m9-memory-check-01. Both source snapshots contain the
approved attachment feature. The snapshots were captured before the later
contrast/ARIA-only repairs; dashboard logic/template/data were unchanged by those
repairs. No post-repair whole-application memory measurement is implied. The
narrow dashboard-materialization conclusion refers to those recorded snapshots.
Existing historical performance report and IEEE screenshots remain unchanged.

### Evidence and cleanup

Final browser evidence: **/private/tmp/phishsense-m9-browser-check-07/browser/**,
including browser_report.json and 36 PNG screenshots. Parent verification_report.json
records stored-data/reward/metric checks and cleanup. Earlier directories 01–06
retain intermediate pass/failure reports; 02's harness assertion and 04's
accessibility findings are resolved, not outstanding defects. Raw fixtures contain
reviewer answer metadata and must remain private, never participant pages/Git.

The held owner removed only each verified state-owned browser schema. All seven
browser-run schemas, six profiling schemas and five pytest schemas (**18 owned
namespaces**) are independently confirmed absent. Final TEST-only read inventory
private final inventory exactly matches the initial inventory: zero
automated schemas and the same three unrelated review schemas preserved. Test
servers were stopped; no manual-review server is left running. No provider
refusal occurred during M9; earlier root cause is still unresolved. On recurrence,
stop without retry/TLS downgrade, preserve ownership/error records, and correlate
TEST pooler logs before further DB work. Never use production as fallback.

Optional Playwright 1.60.0 is installed only in a temporary tool venv, using
existing Chrome 158.0.8127.108. Axe-core 4.14.1 is injected solely by privileged
verification instrumentation from a local file; no participant script, network
fetch, bypass_csp setting or HTTP security-header exception is added. Audit
outputs exclude HTML snippets/password fields. Private credentials are never
printed; password-entry screenshots and browser traces are not recorded.

To reproduce the optional audit engine without changing runtime dependencies:

```bash
AXE_DIR="$(mktemp -d /private/tmp/phishsense-m9-axe.XXXXXX)"
curl --fail --location --output "$AXE_DIR/axe.tgz" https://registry.npmjs.org/axe-core/-/axe-core-4.14.1.tgz
tar -xOf "$AXE_DIR/axe.tgz" package/axe.min.js > "$AXE_DIR/axe.min.js"
shasum -a 256 "$AXE_DIR/axe.min.js"
# Expected: 29348999450cdf2849a8e70b7912fc2da85a849da39c0d0d5394f51d4a9ed95c
.venv/bin/python scripts/verify_milestone9_browser.py \
  --browser-python /private/tmp/phishsense-m9-browser-tools/bin/python \
  --axe-script "$AXE_DIR/axe.min.js" \
  --output /private/tmp/phishsense-m9-browser-audit-new --port 5012
```

Raw artifacts are OS-managed temporary files; keep private copies if needed for
submission. Do not copy account files, state manifests, diagnostic events or
reviewer fixture answers into public evidence or version control.

## Manual Milestone 9 acceptance — not yet performed

Prepare fresh synthetic accounts with the existing TEST-only CLI; commands in
MILESTONE8.md remain valid and now expose the updated attachment UI. Example:

```bash
.venv/bin/python scripts/manage_participants.py prepare
PHISHSENSE_M9_STATE='/paste/the/printed/state.json'
.venv/bin/python scripts/manage_participants.py enroll --state "$PHISHSENSE_M9_STATE" --group experimental
.venv/bin/python scripts/manage_participants.py enroll --state "$PHISHSENSE_M9_STATE" --group control
open -a TextEdit "$(dirname "$PHISHSENSE_M9_STATE")"/P-*.txt
.venv/bin/python scripts/manage_participants.py serve --state "$PHISHSENSE_M9_STATE" --port 5010
```

Use http://127.0.0.1:5010/login in separate profiles. Use each generated Login
email/password, hide credential windows, and do not reuse removed test accounts.
These items remain unchecked pending user observations:

- [ ] Tab to attachment controls, observe visible focus, Enter/Space to expand and
  collapse; with VoiceOver, verify filename and state announcements. Provided
  text is readable; filename-only inspection invents no content.
- [ ] Inspect PDF, DOC, EXE and ZIP examples. No file opens/downloads, no external
  navigation/resource request occurs, and unsafe-looking text stays literal.
- [ ] Both groups have identical inspection affordances, with no answer/difficulty
  IDs or reviewer explanations visible before classification. Link destination,
  Reply-To and permission inspection remain available and inert.
- [ ] Navigate desktop/mobile and enlarged text without lost controls. Verify the
  new table regions can be focused and panned by keyboard without a trap; read
  captions, all columns and reasoning disclosures.
- [ ] Manually review the six contrast uncertainties: login gradient extremes,
  and horizontally clipped results/history text for both conditions. Capture
  observations rather than treating incomplete axe findings as passed.
- [ ] Complete both workflows: first five intermediate, approved experimental
  outcome, fixed control schedule, sequential ten emails, preserved reasoning/
  confidence/timing, feedback/rewards, results/history and participant isolation.
- [ ] Confirm attachment inspection does not feel like a classification cue;
  filenames/evidence remain meaningful and the shared inactive-file note is
  consistent. Record any content/difficulty concern without changing labels.

Suggested screenshots: expanded attachment with focus, collapsed counterpart,
mobile preview/form, focused/panned results table, correct/incorrect feedback,
completed results for both groups, history/dashboard, and the measured memory
comparison table. Use only synthetic data and exclude credentials/hidden headers.
After manual testing, Ctrl-C then explicitly clean up only the state-owned schema:

```bash
.venv/bin/python scripts/manage_participants.py cleanup --state "$PHISHSENSE_M9_STATE"
open -a TextEdit "$(dirname "$PHISHSENSE_M9_STATE")/cleanup.txt"
```

## Research readiness boundary

Milestone 9 verification addresses the current prototype. Formal pre/post
assessments, researcher reports/exports, and final cross-component/protocol
readiness remain later milestones in the supplied HLDD. Production migrations
006/007, refined-corpus activation, backend grants, real enrollment and deployment
remain separately authorized actions. The eight-advanced-scenario pool still has
no spare capacity for five distinct hard emails under pair exclusion; no data
was fabricated to expand it. No statement here authorizes participant recruitment
or certifies a final research-ready system. VERSION remains 0.8.0 and nothing was
staged, committed, pushed or tagged.

## December 10 — full regression and manual acceptance continuation

The updated Draft3 HLDD was reread directly. Milestone 9 maps to T51 database
regression, T52 browser/accessibility/usability, T54 performance/stability and
T55 evidence/defect resolution. T50 attachment inspection is explicitly approved
within this work; T53 final research readiness belongs to Milestone 12. No
assessment, export, researcher administration or production deployment feature
is implied by completing this verification.

### Six specific outstanding contrast checks

These are six page/condition instances, not six confirmed failures. Use Chrome
DevTools device mode at 390 CSS pixels for the mobile tables; use desktop width
for the login gradient. Use the same browser zoom for comparisons. Record viewport,
zoom, sampled foreground/background, measured ratio and screenshot for each.
Use a local color-contrast analyzer or DevTools color picker; do not upload private
screenshots to an external service. Normal text must reach 4.5:1, large text 3:1
(at least 24px regular or approximately 18.7px bold). Inspect actual composited
background beneath text, including translucent cards, rather than comparing the
CSS gradient endpoints alone. Visual readability alone does not establish ratio.

| Check | Page and condition | Specific verification |
|---|---|---|
| C1 | Logged-out login, experimental browser profile | At desktop width inspect intro copy, eyebrow, preview header/message/status and footer against the gradient at each text location. Sample the lightest background under each affected text run. Check the darkest region too; save ratios and full intro screenshot. |
| C2 | Logged-out login, control browser profile | Repeat C1 independently in the control profile. The page should be identical; record that equivalence rather than assuming it. |
| C3 | Experimental completed results, mobile | Tab to each named table region; pan from leftmost to rightmost columns with keyboard and trackpad. Measure headers, body text, status badges and expanded reasoning once fully visible. Confirm clipped text becomes readable without lost content or focus. |
| C4 | Control completed results, mobile | Repeat C3 for the control result, including incorrect outcomes and their badge colors. |
| C5 | Experimental history, mobile | Focus/pan Completed sessions and Historical difficulty performance tables through their full width. Measure headers, links and body text after revealing each clipped column; screenshot both edges. |
| C6 | Control history, mobile | Repeat C5 in the control profile, checking all recorded outcomes. |

### Structured manual acceptance record

Use two separate browser profiles to avoid shared cookies. Enable macOS keyboard
navigation in System Settings and browser Tab navigation for all controls.
Turn VoiceOver on/off with Command-F5 (or Fn-Command-F5); VO means Control-Option.
With Quick Nav off, test normal Tab/Shift-Tab and Enter/Space, then use VoiceOver
navigation to verify names, roles and state announcements. Capture only synthetic
content; keep credential documents and password fields out of screenshots.

| ID | Action | Expected behavior / evidence to capture |
|---|---|---|
| A1 | Login with each private synthetic account; try a wrong password once | Correct account reaches its dashboard, wrong password is rejected without exposing account details. Screenshot dashboard, not credentials. |
| A2 | Tab forward/back through dashboard and inbox; use VoiceOver headings/links | Logical order, meaningful names, visible focus and no keyboard trap. Capture focused inbox item. |
| A3 | Open the next allowed email; attempt a later locked item normally | Required sequence is enforced; future answer keys, classifications, quotas and internal IDs are not disclosed before answering. |
| A4 | Tab to attachment summary; Enter then Space to toggle; read with VoiceOver | Filename, disclosure role and expanded/collapsed state announced; focus retained; preview readable. Screenshot expanded and collapsed states. If a session has no attachment, use an additional synthetic session; do not infer success from absence. |
| A5 | Inspect available DOC/PDF/ZIP/EXE representations | No download/open dialog, navigation, execution or external request. DevTools Network should show only local application traffic. Missing excerpt shows filename rather than invented contents. |
| A6 | Inspect link destinations, Reply-To and permission evidence where available | Inspection stays local/inert, exact apparent destination/evidence is readable, no answer clues or reviewer notes appear. |
| A7 | Submit empty reasoning/unselected confidence, then a complete response | Required inputs enforced; correct/incorrect feedback immediate; confidence, reasoning, elapsed time and progress retained. Screenshot form validation and feedback. |
| A8 | Experimental: finish five intermediate items, then complete session | Approved five-response evaluator drives the remaining difficulty; ten ordered items, rewards and feedback persist across refresh. Do not inspect hidden classifications to manufacture performance. Screenshot baseline boundary and final results. |
| A9 | Control: finish all ten items with different performance from A8 | Fixed I,I,I,I,I,E,H,I,E,H schedule remains performance independent. Ten items, identical inspection capability, points/budget rules unchanged. Record observed sequence privately. |
| A10 | Check both completed sessions and history | Correct counts, accuracy, confidence/time summaries, reasoning, rewards and dashboard totals; no other learner data. Screenshot results/history for each profile. |
| A11 | Refresh, navigate away/back and log out/in | No duplicate response or reward; correct account/session restored. Logged-out protected routes redirect to login. |
| A12 | Mobile 390px, 200% zoom, keyboard table panning, VoiceOver | No lost controls/text or focus trap; captions/regions readable; complete C1–C6 measurements. Screenshot focus and both table edges. |

Manual observations remain pending. Automated checks do not certify complete
WCAG conformance or replace participant usability testing. Production migrations
006/007, approved corpus activation, deployment, recruitment authorization and
future assessments/reporting remain separate prerequisites. The unresolved older
connection-refusal root cause is retained; no automatic retry or production
fallback is introduced. UI-version consistency and advanced-pool spare capacity
remain research-planning limitations already documented above.

### Full-suite attempt — blocked, not complete

On December 10, 2026, approximately 9:22–9:28 PM EST, the unchanged guarded
runner executed `.venv/bin/python scripts/validate_milestone6.py tests` against
only the separately verified TEST project. Initial TEST authentication and
verify-full TLS succeeded, with three DNS addresses, 15 observed backend
connections and three pre-existing review schemas. Those schemas were not
owned or removed by this run. An earlier sandbox-restricted invocation stopped
at DNS resolution before any connection or schema operation; its gaierror is
separate from the subsequent genuine connection refusal after network access
was authorized.

**Result: 77 passed, one infrastructure-blocked failure, zero skips, 172 cases
unexecuted because stop-on-first-failure was preserved; elapsed 353.58 seconds.**
This is not a complete 250-case pass or a new complete 77-database-case pass.
The failing case was `tests/test_database.py::test_workflow`, during its call
phase, with psycopg OperationalError categorized as connection refused, no SQLSTATE,
and approximately 0.041-second connection-establishment latency. No assertion
was weakened, no TLS change was made and no retry/fallback occurred.

Recorded passing cases by source file:

| File | Passed in this attempt |
|---|---:|
| tests/test_adaptive.py | 19 |
| tests/test_attachment_inspection.py | 7 |
| tests/test_balanced_selection.py | 22 |
| tests/test_connection_diagnostics.py | 19 |
| tests/test_control_schedule.py | 6 |
| tests/test_dashboard_memory.py | 2 |
| tests/test_database.py | 2 |

The prior 173-case offline pass, five targeted DB passes and complete synthetic
browser run remain separate recorded evidence. Do not add overlapping passes.
Gamification, enrollment/concurrency, participant assignment/isolation and
historical-preservation cases later in the full-suite ordering were not all
reached in this attempt; retain their prior evidence without labeling them a
fresh full-regression pass. Current adaptive, balance/control and memory cases
above passed; full integration regression closure remains blocked.

Diagnostics: **688 attempts, 687 successful, one refused, zero locally active at
exit, local high-water two**. This does not support a claim of uncontrolled
local simultaneous connections; frequent short-lived connections, provider-side
pooler/backend capacity, routing and transient infrastructure remain hypotheses,
not established causes. Authentication/TLS had succeeded repeatedly, so no
credential or certificate defect was demonstrated. Do not infer pooler limits
from local counters or equate negative constraint tests with connection refusal.
The historical root cause remains unresolved. Provider logs around 9:28:12 PM EST
(02:28:12 UTC December 11) should be compared with the preserved diagnostics.

Private evidence directory (not committed or copied to public documentation):
`<PRIVATE_TEST_DIRECTORY>`.
The manifest records **25 owned schemas with drop_committed**; fixture-held owner
connections committed their cleanup, including after the failure. However,
**independent final inventory is unverified**, because the runner deliberately
avoids a fresh connection after refusal. No unrelated schema was removed. These
local cleanup records must not be represented as independent server-side absence
confirmation. Once connectivity is restored, run the guarded read-only inventory,
compare exact owned manifest names, and investigate any residue by ownership
before deletion. Never remove unidentified schemas.

**Review server was not started and no new review accounts were enrolled.**
Starting the browser environment is gated on stable TEST access and independent
cleanup verification. The requested URL will be `http://127.0.0.1:5010/login`
only after launch and an actual HTTP 200 check; it is not advertised as live now.
Use the existing prepare/enroll/serve commands above after the regression blocker
is resolved. They generate two private owner-readable credential files outside
the repository. No credentials are printed here or stored in Git. Leave the
server running once successfully prepared for user acceptance; explicit cleanup
comes only after the user confirms completion.

Current status: local M9 implementation retained; full automated regression
blocked by connection refusal; independent cleanup recheck and live manual
review environment pending. Human VoiceOver, keyboard/usability and C1–C6 contrast
acceptance remain unperformed. Production was not connected to or modified;
VERSION remains 0.8.0. No staging, commit, push, tag, deployment or migration.


## Controlled resume — December 10, 2026, approximately 9:31–9:40 PM EST

### Preflight and recovery of the first interrupted run

The existing guarded inventory-only runner authenticated to the distinct TEST
project with verify-full TLS. Two successful read-only inventory connections,
zero failures, local high-water one. Exact-name comparison with the original
private manifest independently confirmed **all 25 previous owned namespaces
absent**, and the same **three unrelated review namespaces preserved**. No cleanup
mutation was needed or attempted. Initial private inventory evidence suffix:
`phishsense-db-run-<private-run-id>`.

The previously blocked `tests/test_database.py::test_workflow` passed alone in
18.38 seconds: 57 successful connections, zero failed, high-water two, zero active
at exit and independent cleanup confirmed (private suffix n4biwzr6).

Collection was matched by exact pytest node ID against the original 77 passing
cases, excluding the recovered blocked case. The 172 unexecuted nodes consisted
of 120 offline and 52 DB-dependent cases. All 120 offline cases passed in 0.21
seconds with native psycopg connection creation explicitly forbidden.

### Controlled DB batches and stop condition

The unchanged guarded runner was invoked in fresh processes with at most three
DB cases per batch, ten-second pauses between batches, unchanged assertions,
fail-fast execution, per-connection diagnostics and per-batch preflight/final
inventory. Batches 1–11 passed all 33 selected cases and confirmed own cleanup.
Batch 12 passed its first two cases, then encountered an OperationalError
categorized **connection refused** during:

`tests/test_participant_security.py::test_multiple_sessions_identity_balancing_metrics_rewards_and_isolation[control]`

The controller stopped immediately; batches 13–18 were not attempted and no
network retry or browser preparation followed. The failure occurred during
connection establishment at 9:40:30 PM EST December 10 (02:40:30 UTC December 11),
without SQLSTATE, after approximately 0.048 seconds. It is an infrastructure-
blocked test failure, not a demonstrated failed isolation assertion. The test
is not counted as passed. Its experimental counterpart passed in that batch.

**Distinct current-build evidence: 233 passed = 173 offline + 60 DB-dependent.**
The original 77 passing IDs, recovered blocked case, 120 newly executed offline
IDs and 35 newly passing batch IDs are disjoint. This is not a complete suite
pass: **one DB case remains blocked and 16 DB cases remain unexecuted**. No skips
were recorded in this continuation. Repeated earlier targeted passes are not
added to the distinct total.

The passing controlled cases include concurrent last-slot enrollment for both
conditions, duplicate-enrollment rejection, rollback with no orphan accounts,
gamification persistence/duplicate protection/history exclusion, both reward
workflow conditions, mistakes isolation and experimental multiple-session
identity/balance/metrics/reward isolation. Remaining cases listed below prevent
claiming complete fresh participant/history/corpus regression closure.

### Connection measurements and cleanup qualification

Across the recovered individual case plus 12 controlled batches: **773 attempts,
772 successful, one refused, local high-water three, zero active at every run
exit**. The high-water-three run exercised intentional simultaneous enrollment.
The initial read-only inventory adds two successes separately. Successful
connection-establishment latency: median 0.1020 s, p95 0.2464 s, maximum 5.0823 s.
Connection lifetime: median 0.1477 s, maximum 65.6411 s (including deliberately
held fixture owners); these figures measure instrumented local connection
objects, not total provider pooler clients or server-wide utilization.

The prior large run had median establishment 0.1098 s, p95 0.3285 s, maximum
0.6931 s; refusal was about 0.041 s after 687 successful connections. TEST remains
configured for the session pooler. Small batches allowed substantial additional
verification but did **not** eliminate the intermittent issue. No credential,
TLS, local connection-leak or SQL constraint cause has been established. Provider
pooler/routing/backend/transient limits and churn sensitivity remain possible,
not proven. Do not add automatic retries, change connection configuration or
claim a pooler fix on this evidence. Compare provider logs with both precise
UTC windows, including pooler rejection/maintenance and backend capacity events.

Of 37 owned schemas across this resumed DB execution, **34 are independently
confirmed absent**. The final failed batch's **three schemas record drop_committed**
through held fixture-owner cleanup; **their independent final absence remains
unverified**, because no new connection was attempted after refusal. No unknown
or pre-existing namespace was removed. The three unrelated review schemas were
preserved at the latest successful preflight. Before another run, independently
inventory TEST, compare the three exact owned names with that batch's private
manifest and verify ownership before considering removal of any residue.

Private plan, per-batch sanitized logs and distinct-node status are in
`/private/tmp/phishsense-m9-controlled-resume/`. Final failed batch diagnostic
suffix: `phishsense-db-run-<private-run-id>`. Raw manifests, connection events and private
routing details remain outside Git. No production connection or mutation was
performed; no application/configuration change was introduced for this resume.

### Browser review remains gated

No fresh accounts were enrolled and **no server is running on behalf of this
review**. Complete independent cleanup recheck and the 17 remaining DB cases
before claiming automated verification complete and launching review. Once ready,
use the guarded prepare/enroll/serve commands earlier in this document; open
private credential files locally in TextEdit, never paste their contents into
logs or screenshots. The planned URL is `http://127.0.0.1:5010/login`, not a live
endpoint confirmation. It must return HTTP 200 after actual launch. The server
must then remain running until the user confirms manual completion.

Manual checklist A1–A12 and the six contrast measurements C1–C6 above remain
unperformed and unchanged. VoiceOver and keyboard acceptance, responsive table
panning, inert attachment inspection and both ten-email conditions are required.
Production deployment/migrations, activation of the refined corpus and future
research administration remain separate. VERSION remains 0.8.0; nothing staged,
committed, pushed or tagged.

### Exact remaining DB node IDs (one blocked, sixteen not yet executed)

- `tests/test_participant_security.py::test_multiple_sessions_identity_balancing_metrics_rewards_and_isolation[control]` — connection-blocked
- `tests/test_participant_security.py::test_additive_migration_preserves_populated_v070_records_and_rewards` — unexecuted
- `tests/test_participants.py::test_enrollment_capacity_and_immutable_identity` — unexecuted
- `tests/test_participants.py::test_enrolled_training_linkage_and_learner_cannot_choose_group[experimental]` — unexecuted
- `tests/test_participants.py::test_enrolled_training_linkage_and_learner_cannot_choose_group[control]` — unexecuted
- `tests/test_participants.py::test_historical_records_not_enrolled_or_backfilled` — unexecuted
- `tests/test_performance.py::test_completion_atomic_idempotent_and_exact_plan` — unexecuted
- `tests/test_performance.py::test_results_and_history_private_read_only_no_backfill` — unexecuted
- `tests/test_performance.py::test_empty_views_and_start_action_security` — unexecuted
- `tests/test_performance.py::test_tenth_response_completes_before_inbox_and_allows_next_session` — unexecuted
- `tests/test_revision3.py::test_participant_html_cookie_raw_id_rejection_and_replay` — unexecuted
- `tests/test_revision3.py::test_reply_to_and_permissions_visible_only_as_safe_evidence` — unexecuted
- `tests/test_revision3.py::test_legacy_missing_plan_is_preserved_and_new_start_explicit` — unexecuted
- `tests/test_scenario_review.py::test_review_loader_preserves_numeric_ids_and_refuses_history` — unexecuted
- `tests/test_scenario_review.py::test_review_loader_rejects_protected_metadata_changes` — unexecuted
- `tests/test_scenario_review.py::test_revised_corpus_full_workflow[experimental]` — unexecuted
- `tests/test_scenario_review.py::test_revised_corpus_full_workflow[control]` — unexecuted


## Final controlled continuation — automated regression closed; manual review open

The separate TEST project authenticated using existing verify-full TLS and
fail-closed routing safeguards. Independent preflight suffix `3n_vs2ty` confirmed
all three owned schemas from failed batch 12 absent, with exact preservation of
the same three unrelated review schemas. No schema deletion was necessary.

The connection-blocked control multiple-session identity/balance/metrics/reward/
isolation test passed individually in **38.03 s**, with 107 successful connections,
zero failures, local high-water two and independently confirmed cleanup (suffix
`9uxitplc`). All sixteen remaining cases then passed in **eight batches of two**,
with ten-second pauses, fresh guarded-runner processes and independent cleanup
verification after each batch. No assertion, test target, safeguard, transaction
boundary, TLS policy or connection configuration was weakened or changed.

**Consolidated current-build result: 250 distinct passing cases, comprising 173
offline and 77 DB-dependent cases. Zero cases remain blocked, unexecuted or
skipped in this consolidated selection.** This is passing evidence across runs,
not a claim that the earlier monolithic invocation succeeded. Its refusal and
the later batch-12 refusal remain recorded infrastructure failures; their cases
now have passing rerun evidence. Exact pytest node IDs were unioned against the
prior 233 and seventeen pending IDs, so no repeated pass inflated the total.

The sixteen final cases cover additive-migration/historical record preservation,
enrollment capacity and immutable identity, both participant training linkages,
completion idempotency, results/history privacy and no backfill, start-action
security, tenth-response completion, opaque references/replay protection, inert
Reply-To/permissions evidence, legacy-session preservation, protected review
metadata and both full refined-corpus group workflows. Combined with prior
passing adaptive, control/balance, gamification, concurrent enrollment and
attachment/security cases, all collected regression areas now have evidence.

### Measurements and independent final cleanup

Recovered individual case plus eight final batches: **448 attempts, 448 successes,
zero failures, high-water two, zero local active connections at every exit**.
Successful establishment latency median **0.1027 s**, p95 **0.1454 s**, maximum
**0.4453 s**. Lifetime median **0.1368 s**, maximum **37.9066 s**, including held
fixture owners. Initial and final read-only inventories add four successful
connections separately. No retry, pooling change or production fallback occurred.

Each final run confirmed cleanup. A further independent TEST inventory (`4pvs_gq4`)
confirmed all seventeen final schemas absent and the same three unrelated review
schemas unchanged. Exact-name comparison across **all 79 regression-owned schemas**
from the interrupted and resumed runs confirmed none remained. This statement
precedes creation of the deliberately retained fresh manual-review schema below.
No unrelated namespace was dropped or claimed as owned.

The intermittent session-pooler refusal root cause is **still unresolved**.
This stable continuation supplies additional evidence, not proof of an
infrastructure fix. Retain private diagnostics and compare provider logs with
previous failure windows; do not introduce retries or architectural changes on
this result alone. Private consolidated evidence and per-batch manifests remain
under `/private/tmp/phishsense-m9-controlled-resume/` outside Git.

### Live manual-review handoff

A fresh owned TEST-only review schema was created with all 27 local reviewed
scenarios. Two new pseudonymous participants were enrolled through the guarded
researcher CLI, one experimental and one control. No real accounts/history were
copied. Both credentials are generated secrets in owner-private files, never in
this document, source control or screenshots. The reusable CLI retains an `m8`
temporary-directory/cookie prefix; it runs the current Milestone 9 source/UI.

**Running URL: http://127.0.0.1:5010/login — verified HTTP 200.**
Use separate browser profiles for the two participants. Open the private files
locally with these commands; use the Login email and Password inside each file:

```bash
# Experimental/adaptive synthetic participant:
open -a TextEdit '<PRIVATE_TEST_DIRECTORY>'
# Control/non-adaptive synthetic participant:
open -a TextEdit '<PRIVATE_TEST_DIRECTORY>'
```

Follow A1–A12 and C1–C6 above. Login and inspect the dashboard/inbox first; test
keyboard/VoiceOver attachment expansion and inert evidence; verify required
reasoning/confidence and immediate feedback; complete both ten-email conditions;
check persistence, rewards, results/history isolation, mobile table panning and
six contrast measurements. Capture synthetic content only. If an allocated
session lacks an attachment, record that limitation and use another synthetic
session rather than marking attachment inspection passed without observing it.
Do not assume every file extension appears in two randomly selected sessions.
The existing ten corpus/hostile attachment fixtures retain automated coverage.

The review server is intentionally left running pending user completion. The
owned manual schema remains intentionally present. Do not invoke cleanup during
review. After user confirmation, stop only this review server and explicitly run:

```bash
.venv/bin/python scripts/manage_participants.py cleanup --state '<PRIVATE_TEST_DIRECTORY>'
```

Then independently verify that owned namespace is absent, preserving unrelated
schemas. No automatic deletion is scheduled. The agent retains the running
server session for shutdown after authorization.

### Remaining acceptance and research limitations

Human VoiceOver, keyboard/usability, C1–C6 contrast measurements and user browser
acceptance remain unperformed. The prior automated axe result is zero detected
violations with six incomplete contrast instances, not WCAG certification.
Performance evidence still shows reduced temporary dashboard allocation, no
established retained/RSS improvement and slower instrumented latency. The
advanced pool has no spare capacity; existing preview-evidence availability and
UI-version consistency remain research considerations. Production migrations
006/007, corpus activation/deployment and actual recruitment are not authorized.
Assessments/reporting and final research-readiness integration remain later
milestones. No application behavior or scenario was changed in this continuation;
no production connection or mutation, staging, commit, push, tag or version change
occurred. VERSION remains 0.8.0.


## v0.9.0 final release preparation

The user reported: “Manual testing for Milestone 9 has been completed successfully
for the functionality I reviewed.” No item-level checklist or contrast ratios
were supplied. Clarification was requested before marking A1–A12/C1–C6 passed.
Only **general acceptance of reviewed functionality** is recorded; individual
VoiceOver, keyboard-only, 200%-zoom/responsive-table and measured contrast items
remain **unverified**, not failed or automatically passed. The six incomplete
axe contrast findings remain open manual observations. This qualification applies
to release documentation and is not a claim of WCAG certification.

All 250 distinct automated passing test IDs (173 offline / 77 DB) remain supported
by the controlled-run evidence described above. Earlier connection failures remain
visible and their root cause unresolved. Raw private manifests, credentials and
account records are not part of this release. No full database rerun was needed
for documentation/version-only finalization; final offline checks are recorded
below after execution.

The actual review server was stopped gracefully. Only its ownership-verified
TEST schema was dropped, then an independent guarded read-only inventory
confirmed its absence and exact preservation of three unrelated namespaces.
The 79 regression-owned schemas had already been independently confirmed absent.
No live review environment or credentials are distributed with the release.
Historical ephemeral launch instructions above are checkpoint evidence, not
current live URLs or valid reusable credentials.

VERSION is updated to 0.9.0, with matching README/changelog/release notes.
Historical milestone/release documents and historical profiling version labels
are preserved. Existing `.env.example` changes and duplicate `performance_evidence/`
remain excluded. No scenario, adaptive rule, control schedule, scoring formula,
participant assignment, production schema, record or deployment is changed.
Production migrations 006/007, corpus activation and deployment still require
separate explicit authorization. No UI redesign or subsequent milestone begins.

Final pre-commit checks: **173 offline passed, 77 DB cases deliberately deselected,
0.36 seconds**, zero failures/skips. Native database access was forbidden for this
run. Python syntax, whitespace, configured-secret/private synthetic-account value
scan, explicit 23-file scope and release-version consistency checks passed.
No new comprehensive database run or new memory measurement is claimed.
