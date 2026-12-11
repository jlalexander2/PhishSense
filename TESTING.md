# PhishSense testing — v0.9.1

Install the application requirements and configure credentials locally using
`.env.example`. The example contains placeholders only; actual environment files,
certificates, databases and local recording credentials are not committed.

```bash
python -m pip install -r requirements.txt
python scripts/validate_milestone6.py --inventory-only
# After inventory/ownership verification, use explicit controlled test targets:
python scripts/validate_milestone6.py tests/test_gamification.py::test_atomic_rollback_and_database_constraints
```

The current local suite contains **315 tests** (231 offline and 84 DB-dependent).
Recorded passing evidence covers all 315 across controlled runs, not a single full-suite invocation.
The released v0.9.0 checkpoint had 250 tests (173 offline / 77 database).
The milestone checkpoints below retain their historical counts. Without TEST_DATABASE_URL, database tests
explicitly skip; those skips do not demonstrate successful Supabase validation.
Set TEST_DATABASE_URL locally to a disposable Supabase development database or an
authorized test target in a different Supabase project from DATABASE_URL. The runner
and fixtures reject production fallback and unverifiable project identities. TLS uses verify-full and the configured trusted CA.

Database fixtures create unique phishsense_test_* schemas and synthetic records,
then remove their schemas. They do not use real accounts or public training
records. Test login passwords and Flask signing keys are generated at runtime,
not published reusable credentials. Do not point a schema-creation test role at
an unapproved database.

Coverage includes registration/login, password hashes, PostgreSQL constraints and
rollback, read-only SQLite migration, scenario import validation/idempotency,
ordered ten-email workflows, feedback, reasoning/confidence/timing/progress,
adaptive threshold boundaries, fixed control scheduling, matched-pair exclusion,
hard-pool capacity, legacy protocol protection, recurring errors, exact metadata
associations, learner isolation and read-only summary access.

Browser validation completed high/low experimental and high/low control profiles
and verified the new mistake summary. Local browser launchers and recordings
are intentionally kept outside the submission because they contain demo login
information or machine-specific setup. These are optional and are not required
by pytest or the production application.

For future validation, use explicit controlled batches against only the verified
disposable TEST target, record failures/skips honestly, compare owned synthetic
records as appropriate, and independently verify temporary-schema cleanup.
Never query production to obtain comparison hashes for TEST validation. Stop on a connection failure;
do not weaken certificate verification or repeatedly retry. Historical pooler
refusals were intermittent; successful runs showed no connection leaks or backend
saturation, but their original cause was not conclusively established.

## Milestone 4 submission validation — November 10, 2026

The complete suite passed **52 tests, 0 failures, 0 skips** against Supabase in
149.68 seconds after replacing fixed test login secrets with runtime-generated
values. All five public application-table hashes remained unchanged. The run
reported zero connection failures and zero test connections left open. Previously
verified Chrome workflows cover both groups and the read-only mistake summary.
No production imports, migrations, group assignments or server restarts were
performed to prepare this submission.

## Milestone 5 release validation

Run `.venv/bin/python scripts/validate_milestone5.py` with an explicit separate
TEST_DATABASE_URL. The complete suite passed 69 tests with zero failures and zero
skips in 295.34 seconds on November 15, 2026. Production table hashes remained unchanged and all
generated test schemas were removed. Coverage additionally includes session
metrics, historical comparisons, atomic/idempotent completion, learner results,
reasoning escaping, access isolation, and protected next-session starts.

## Milestone 6 development validation

The suite now includes T25–T30 coverage for learner dashboard summaries, account
form CSRF, bounded and ambiguous inputs, inert hostile email content, signed
cookie handling, cross-learner access, and inventory fallbacks. Run the same
credential-safe validation runner shown above; it discovers all current tests.
The independent local-browser safety smoke check is
`.venv/bin/python scripts/verify_content_safety.py` (installed Chrome required).
See [MILESTONE6.md](MILESTONE6.md) for results and scope. Historical 69-test
Milestone 5 results above remain the evidence for the v0.5.0 release.

The November 22, 2026 Milestone 6 integration run stopped with 82 passed, one
connection-failed test and one connection error during teardown. Ten cases were
not reached. Final production hash comparison and generated-schema cleanup
could not be confirmed; no automatic database retry was attempted. This is not
a full-suite pass. See MILESTONE6.md before rerunning database validation.
The ten unreached offline cases subsequently passed separately (10 passed in
0.17 seconds), without database access. This gives 92 distinct passed cases across
the runs, with the single database workflow still blocked and cleanup unverified.

## Email realism refinement

The current suite includes 25 additional presentation cases (118 total): reserved
fictional destinations, inert inspectable links, escaped labels/attachments,
preserved warning evidence, context extraction, class/group/difficulty parity and
draft integrity. The earlier connection-blocked workflow subsequently passed in
a distinct disposable-project schema, with production hashes unchanged and zero
generated test schemas remaining. Full refinement regression validation remains blocked by a renewed connection
failure; see MILESTONE6.md for exact results.

Latest refinement run: 106 passed, one connection-failed test, one teardown
connection error in 289.54 seconds. Eleven cases were not reached. Ten offline
cases passed separately; the other unreached completion workflow passed targeted
validation earlier. There are 117 distinct successful current cases across runs,
with start-action validation still blocked. Final production hashes and cleanup
are unverified for this full run. Do not report 118 tests passed.

## Final resumed validation — November 22, 2026

All **118 distinct cases now have passing results**, with no skips, across bounded
runs: 19 passed (66.33s), 50 passed (142.42s), 36 passed before one setup connection
error (114.15s), then all 15 incomplete cases passed (36.29s) after an independent
verified read-only stability check and safe empty-fixture cleanup. Two integrity
cases were repeated, so there were 120 successful executions covering 118 cases.
This is not an uninterrupted single-process pass; the intermediate error is
retained in the record.

The setup error was TCP connection refused in psycopg.connect(), SQLSTATE None.
It is separate from the intentionally caught 23505/23514/23503 errors in the
negative integrity tests. The read-only probe passed for 365.78 seconds with 36
held and 36 fresh-connection checks. Observed test-process connection peaks were
one, with none left open. A definitive root cause of the intermittent refusal
remains unknown.

Final generated-schema count: zero; existing manual-test schema retained.
Completed-batch production hashes matched, as did the final saved cleanup-baseline
comparison. Failed processes could not complete their own final snapshots; this
gap is not retroactively claimed as verified. No production writes, TLS changes,
credential changes, application changes, commits or version updates were made
during the resumed investigation. Details: MILESTONE6.md.

## Revised-corpus browser review

The current suite contains 127 cases, adding nine checks for revision content,
isolated test-only loading, unchanged numeric IDs/metadata, nonempty-target
refusal, missing/wrong project and public/TLS guards, and full workflows against
the revised corpus. `SCENARIO_REALISM.md` describes the intentionally retained
review schema and separate reviewer browser address. Automatic test schemas
remain transient and are checked independently.

Revision-2 final result: all 127 distinct tests have passing evidence across
bounded runs (22/50/18/42, plus a nine-case final corpus rerun), no skips. Each
database batch reported matching production hashes and zero automated test
schemas. A separate browser-review schema is intentionally retained, and is
explicitly not an uncleaned automated-test fixture. Chrome hostile-content and
live-review checks passed. Original production rows match the saved older
baseline; additional activity predates revision preparation. Earlier network
refusals remain an unresolved operational history, not a failed current content
assertion. No production activation or release was performed.

## Third review revision

133 distinct current cases passed in bounded disposable-project batches:
24 (100.70s), 57 (142.53s), 18 (123.78s), 34 (49.72s), no skips. A strengthened
legacy fallback-form test passed separately (5.72s). All completed-batch
production hashes matched; automated test schemas and open observed test
connections were zero. New tests cover opaque references, server-side mapping,
raw-ID rejection, replay of a complete signed cookie, paired permission parity,
reviewer metadata omission, pool capacity and legacy row preservation. The old
workflow tests now use real opaque references rather than bypassing that guard.
Chrome security/live-review checks passed. See SCENARIO_QC_REVISION3.md.

## Final targeted refinement validation

137 distinct cases passed across bounded/resumed runs: 29 (107.30s), 57
(142.78s), 13 before one TCP-refused test plus teardown error (53.23s), five
incomplete cases resumed successfully (78.90s), and 33 (40.58s). No skips or
unresolved assertion failures. Final production hashes match the starting
baseline; automated test schemas are zero. Prior review/manual schemas remain
intentionally retained. Chrome safety and live review passed.

The final audit separately found 9/1 phishing/legitimate exposure in the current
control selection (5/0 baseline). This methodological issue is not a failed code
assertion and was not changed under a content-only refinement request. Explicit
approval is needed to balance predetermined items without altering the schedule
or rewriting existing sessions. See SCENARIO_FINAL_REFINEMENT.md.

## Balanced selection protocol (approved local Milestone 6 refinement)

New sessions use `rules-v4-balanced-selection`: 2P/3L intermediate baseline,
3P/2L remainder and 5P/5L overall. Control difficulty order and experimental
thresholds are unchanged. Old-protocol records/plans are not rebalanced. See
[BALANCED_SELECTION.md](BALANCED_SELECTION.md) for behavior and current results.
Earlier 137-case validation records above refer to earlier local builds.

The disposable-only runner also supports bounded test paths/node IDs:

```bash
.venv/bin/python scripts/validate_milestone6.py tests/test_balanced_selection.py
.venv/bin/python scripts/validate_milestone6.py tests/test_milestone6.py tests/test_mistakes.py
```

With no targets it discovers the complete suite. It requires explicit, distinct
TEST_DATABASE_URL, verifies disposable authentication/TLS before tests, guards
real connections against production routing, suppresses credential-bearing
tracebacks and stops at the first failure. It does not connect to production or
perform production hash comparisons. Cleanup checks compare generated schemas
against the starting set, preserving unrelated manual/review schemas. The test
fixture retains its schema-owner connection for cleanup instead of requiring a
new teardown handshake. There is no automatic reconnect/retry or TLS downgrade.

The current suite collects 159 cases, including 22 balanced-protocol cases.
Completed-run results are recorded in BALANCED_SELECTION.md; collection alone is
not a passing test result.

## Milestone 6 handoff checkpoint — November 22, 2026

Implementation substantially complete — final database regression testing and manual browser verification pending.

Current evidence: 126 distinct passes of 159 cases; one connection-blocked case,
32 database cases not rerun, zero reported assertion failures and zero skips.
Feature development and further tests are stopped at the user’s request.
See [MILESTONE6_HANDOFF.md](MILESTONE6_HANDOFF.md) before resuming verification.

## Local v0.6.0 packaging checks

Current local application metadata is v0.6.0; the latest published release remains
v0.5.0. This does not change selection-protocol identifiers or establish full
validation. The checkpoint remains 126 distinct passes, one connection-blocked
case and 32 database cases not rerun (159 collected; zero reported assertion
failures/skips). Packaging checks are offline only; see releases/v0.6.0.md.

Post-version-update offline validation: 105 passed, 54 database-dependent cases
deliberately deselected, zero skips (0.33s); compilation and whitespace checks
passed. No database case was rerun and no additional distinct suite passes are
claimed. Nothing was staged or committed during preparation.

## Milestone 7 local reward validation

See MILESTONE7.md for the T31–T35 rules, additive migration, activation boundary
and exact remaining node IDs. Current collection has 193 cases: 155 distinct
current passes, one infrastructure-blocked setup case and 37 DB cases pending
(including two strengthened reward assertions). All 127 offline cases passed;
66 database cases were deliberately deselected in that offline run, not skipped.
Do not sum overlapping batch counts or claim a complete suite pass. New-handler
workflows passed for both groups with good and poor performance. The guarded
runner stopped at a connection refusal; a fresh read-only TEST check confirmed
zero leftover automated schemas. No production connections/writes occurred.

Canonical schema.sql includes the new empty-install reward tables. Existing
production remains unmigrated and rewards stay disabled there until separately
approved migration 006. The test fixtures apply DDL only to generated TEST
schemas. The previous dashboard memory optimization remains local and intact.


### Milestone 7 resumed verification — December 1, 2026

Latest guarded TEST-only full-suite attempt: 51 passed, one connection-refused
OperationalError in test_database.py::test_workflow, stopped after 233.25 s.
No assertion mismatch or teardown error was reported. The previously pending
balanced/historical/control and dashboard-memory cases added 14 distinct passes.
Current combined evidence: 169 of 193 distinct cases passing, two DB cases
connection-blocked, 22 DB cases pending (including strengthened reward checks).
No skips occurred; the stopped remainder is unexecuted. Final schema inventory
also refused, so current cleanup is unverified. No production connection or
migration occurred. See MILESTONE7.md for exact pending cases, investigation,
conditional browser commands and manual checklist. Do not interpret this as a
complete full-suite pass or a resolved infrastructure issue.


### Milestone 7 diagnostic corrections and controlled resumption (current)

All 24 previously pending/blocked DB cases passed in four individual runs and
five four-case batches, with at least 60 seconds between batches. Added 18 offline
diagnostic tests. Current evidence is 211 distinct passing cases (145 offline +
66 DB across runs), zero unresolved failures/blocks/pending cases; this is not a
single full-suite invocation. The final offline run passed 145, deselecting 66 DB
cases without skips. Measured nine successful DB runs: 419/419 connections,
zero connection failures, high-water two, active zero at exit; cleanup confirmed
for each. Independent final TEST inventory: zero automated schemas and the same
three unrelated review schemas preserved. Earlier refusal remains unexplained.
The TEST-only browser launcher passed startup/login HTTP 200/shutdown-cleanup
smoke verification; manual feature/accessibility verification remains pending.
See MILESTONE7.md for run-specific evidence, measured latency/lifetimes and commands.
No production access, migrations, version changes or Git publication occurred.


### v0.7.0 manual acceptance and release boundary

The user reports successful manual testing of the gamification functionality
tested. An itemized completion list was not supplied; unspecified manual checks
are not marked performed. The actual review server was stopped gracefully; its
cleanup marker and independent TEST inventory confirmed own-schema removal,
zero automated schemas and three unrelated review schemas preserved. Production
migration remains a separately authorized deployment prerequisite. Final offline
release checks and publication do not constitute deployment or new DB testing.


### Unreleased Milestone 8 validation — December 6, 2026

237 distinct cases passed across recorded runs: 160 offline and 77 guarded TEST
DB cases; zero failures, skips or unexecuted DB nodes. This is not a single
monolithic invocation. The full existing DB regression, simultaneous capacity
races, duplicate/rollback/isolation, multiple enrolled sessions and populated
v0.7.0-to-007 migration integrity passed. 1,807 native connections and closures
were measured without connection failures; cleanup independently confirmed all
77 pytest schemas absent, the CLI smoke schema removed, and three unrelated
review schemas preserved. Manual acceptance remains pending. Old intermittent
refusal cause remains unresolved. See MILESTONE8.md for scope, limitations,
private evidence references and safe review commands. No production access or
migration, Git publication, version change or new memory profiling occurred.


### v0.8.0 release acceptance

The user confirmed successful Milestone 8 manual acceptance and screencast
completion. Detailed item-level observations were not supplied; no unchecked
manual item is independently certified. The actual port-5010 review server was
stopped gracefully, its owned schema removed, and a separate guarded read-only
TEST inventory confirmed zero automated schemas and preserved three unrelated
review schemas. Production 006/007 migrations were not run. The release retains
237 distinct passing cases across controlled runs (160 offline / 77 DB), zero
failures/skips, 1,807 successful measured connections/closures, and the unresolved
earlier refusal root cause. Final release checks run offline only; no new full
DB regression or memory-profile measurement is claimed. See MILESTONE8.md.


## v0.9.0 — consolidated Milestone 9 verification

250 distinct cases have passing evidence across controlled current-build runs:
173 offline and 77 database-dependent. Earlier large-run and controlled-batch
connection refusals remain recorded, followed by passing isolated reruns; this
is not a claim that every invocation succeeded. No assertions/safeguards weakened.
Final continuation: 448 successful native connections, zero failures; independent
cleanup verified all 79 regression schemas and the manual review schema, preserving
three unrelated review namespaces. Root cause of intermittent refusal unresolved.
Both Chrome ten-email workflows and ten inert attachment fixtures passed; axe
reported zero violations with six manual contrast uncertainties. User reported
successful testing of reviewed functionality without an item-level record;
VoiceOver and other unspecified manual checks remain unverified. See MILESTONE9.md
and MILESTONE9_PERFORMANCE.md. Production was not accessed or migrated.


## Supplemental v0.9.1 acceptance (December 11, 2026)

VERSION is 0.9.1 for the authorized source release. All six supplemental UI phases are visually approved; the
user confirmed all 18 manual session-persistence checks across both conditions
passed. Current distinct evidence: **231 offline + 84 database = 315 passes**,
zero remaining blocked/unexecuted cases. The final offline run passed 231 with
84 DB cases deliberately deselected and native database connections prohibited.
Do not count deliberate exclusions as DB passes or the targeted contrast samples
as extra pytest cases. No completed tests were rerun during documentation-only
release preparation.

Both guarded Chrome workflows passed logout/login at response five, completion
of the same session, ordering, group behavior, balance/pair rules, stored metrics
and rewards. Axe found zero violations across 37 screen instances; its six
incomplete contrast states were separately measured: 240 samples passed, minimum
5.65:1. Human accessibility items remain pending in UI_ACCESSIBILITY_REVIEW.md.

Independent inventory confirmed 90 regression-owned schemas and the automated-
browser schema absent. Seven older review namespaces and a fresh manual review
schema were intentionally preserved at that checkpoint. No subsequent cleanup is
claimed. The historical refusal root cause remains unresolved despite 1,490
successful measured connections/closures in the controlled continuation. See
DATABASE_CONNECTION_INVESTIGATION.md, SESSION_PERSISTENCE_CORRECTION.md and
V091_RELEASE_READINESS.md. No production migration/deployment is part of this work.
