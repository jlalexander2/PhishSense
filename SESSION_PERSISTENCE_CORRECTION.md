# Supplemental functional correction — persistent training-session resume

Post-Milestone 9 work, not an additional formal milestone. All six visually
approved UI refinement phases are preserved. Intended future release remains
v0.9.1; VERSION remains 0.9.0. No production access/migration, publication or
historical cleanup. Automated verification and manual acceptance status are
recorded at the final checkpoint below. **Current status: manually accepted after all 18 checks passed for both conditions; release authorization pending.**

## Confirmed cause and implementation

Logout/login correctly clears signed browser session state. Previously, GET entry
through Training/Inbox then treated the absent training_session_id as no session
and created a row, while POST /training/start had a separate pending-session lookup.
Repeated navigation after cookie loss could therefore create unintended sessions.

`training_entry_session` now unifies GET /inbox (including the /training redirect)
and the protected POST /training/start lookup/create paths. It locks the authenticated
learner's users row FOR UPDATE before checking existing sessions and holds that
lock through the original creation commit. Concurrent callers under normal READ
COMMITTED isolation see the committed pending row rather than both creating one.
This is a PostgreSQL row lock, not an in-process mutex, retry or connection pool.
No migration/unique constraint is needed; a new unique constraint would conflict
with the explicitly preserved old duplicate rows.

The entry helper does NOT lock a training-session row after locking its user:
response recording already locks session then user (rewards). Using ordinary
session SELECTs here avoids reversing that lock order. Existing response locks,
recording transactions and unique reward/decision protections are unchanged.
The application creation paths are serialized; this is not a claim that arbitrary
administrative SQL can no longer insert duplicate rows outside the application.

## Selection and explicit-new-session policy

1. Keep the current browser-linked session if it belongs to the learner, is unfinished
   and has a saved plan. Never adopt a foreign cookie-referenced session.
2. Otherwise restore the learner's newest unfinished saved plan (session_id DESC),
   preserving its stored protocol, order, difficulty, group, participant ID, response
   history and reward eligibility. Historical saved protocols are not upgraded;
   the existing evaluator already ignores unsupported historical versions.
3. Ordinary GET entry with an existing completed browser-linked session and no
   pending saved plan shows its completion view rather than silently creating another.
4. On a fresh browser with a missing-plan legacy row and no resumable plan, restore
   the row and retain the existing 409/explicit-new-session UI. Do not invent a plan.
   The explicit protected POST can start a new supported session while leaving
   that old row unchanged, as the existing legacy workflow already permits.
5. When no session exists to resume, entering training creates a session as before.
   The protected POST intentionally starts another after completion, or resumes
   the pending session if another tab already started one. CSRF checks are unchanged.

Existing duplicates are NOT reconciled. An already active owned older duplicate
remains the current choice; a fresh login chooses the newest saved unfinished row.
Other rows remain in history, untouched. Operators needing a different historical
choice or cleanup must obtain a separate data-handling decision. There is no new
session-picker UI, automatic merge, deletion, backfill or completion.

## Cookie, form and timing behavior

`bind_training_session` hydrates only from the selected database row. The existing
after-response hook still removes plans/IDs from signed cookies. Binding the same
session with a nonce preserves active-item/form/timing state, so refresh/navigation
does not reset an already-open item's elapsed timer. Selecting/restoring a session
without its nonce issues a new opaque-reference nonce and removes stale active-item,
form and timer state. Login/logout clear authentication state exactly as before.

After reauthentication the participant opens the next unanswered item with a fresh
form/timer. Already stored response times, confidence, reasoning, correctness,
difficulty/evaluations, points, badges and budgets are never recomputed or rewritten.
Unsubmitted form drafts are not persisted across logout; no draft-saving feature
or server-side signed-cookie revocation system is introduced by this correction.
Old references/forms are not revived into the new authenticated browser session.

## Research/data boundaries

Adaptive five-response thresholds, fixed controls, ten-email length, balanced
quotas, pair exclusions, scenario provenance, assignment/enrollment constraints,
metrics, reward rules and approved interfaces are unchanged. Only normal subsequent
answers may advance a resumed session through the existing recording/evaluation/
completion transaction. Lookup/binding itself does not update training, response,
reward, achievement, decision or research-enrollment rows. Dashboard/history retain
accurate counts of ALL older unfinished rows; they are not hidden to fake cleanup.

## New regression coverage

`tests/test_session_persistence.py` adds seven real PostgreSQL cases and two offline
cookie-state cases. Coverage includes both conditions' logout/fresh-browser resume
and successful completion, byte-equivalent snapshots after resume, stored adaptive
plan/control schedule, independent browser tabs, intentional subsequent starts,
concurrent GET/GET/POST entry, concurrent fifth-response replay plus resume, single
award/decision, preserved existing duplicates/unsupported saved history, foreign
cookie rejection and missing-plan legacy behavior. Cookie tests cover live-timer
preservation and stale form/timer removal on changed binding.

An initial new fixture omitted enrollment identity on synthetic historical/foreign
rows and PostgreSQL correctly raised 23514. The fixture was corrected to supply
its required participant/group values; no DB constraint, assertion or application
validation was weakened. It was not a connection refusal. All seven new DB cases
subsequently passed. The prior three passing cases were retained by exact test ID.

The current complete collection is 315 cases: 231 offline / 84 DB-dependent.
Offline checkpoint: **231 passed, 84 deliberately deselected**. The broader database
suite runs via unchanged guarded diagnostics in sequential batches of at most two,
with pauses, exact-node deduplication, independent own-schema cleanup and stop on
first failure. Private run manifests remain outside Git. No automatic retry,
certificate downgrade, pooler mode/configuration change or production fallback.
Final distinct results follow once controlled verification finishes.

## Browser and manual-review plan — not yet executed

Optional --resume-check in the existing guarded browser harness logs out after five
responses, logs back in and finishes the same ten-email session in both conditions.
It checks restored inbox progress and owner-side single-session counts alongside
all existing metrics/reward/order/balance/pair assertions. All previous UI/browser
assertions remain; optional registration/error coverage remains available.

A NEW owned TEST review schema will hold one two-response unfinished session per
synthetic condition. Real route submissions create one correct and one incorrect
response, earned points and the actual fictional budget. TEST-only preparation
also exercises logout/login restore and compares saved rows before/after. No
prior review data is reseeded or deleted. This small unfinished dataset lets the
user verify resume/completion without completing two whole sessions from scratch.

Manual acceptance (pending):

- [ ] Login and record progress, current points/budget, next message and mistake state.
- [ ] Open an item, refresh and return through Dashboard/Resume Training; verify
  saved responses and next-item ordering remain, without additional session rows.
- [ ] Use the real logout confirmation, close/reopen the browser or use a fresh
  profile, login again and resume; verify the same session/progress/rewards.
- [ ] Use two tabs/profiles for the same account and repeat navigation/start actions;
  no new unfinished session should appear or duplicate reward be awarded.
- [ ] Continue to five responses, review the normal adaptive/fixed behavior, then
  complete ten. Check saved reasoning/confidence/results/awards and history.
- [ ] Refresh the completed inbox; it remains completed. Use the protected Start
  another session action intentionally; a fresh session is allowed, and other
  tabs entering training should restore that new pending session.
- [ ] Repeat with the other condition; no cross-learner records/plan can be accessed.

This functional check does not mark any unverified VoiceOver/contrast/zoom item
passed. Final visual refinements, manual acceptance, infrastructure investigation,
production deployment/migrations and actual research-readiness authorization remain
separate. VERSION and Git publication must wait for explicit authorization.


## Current verification checkpoint — connection-blocked

**231 offline tests passed; 84 DB cases deliberately deselected** at the offline
checkpoint. Controlled real TEST execution has **26 distinct DB passing cases**,
including all seven newly added correction cases. Thus **257 distinct current-build
cases have passing evidence**, not a full 315-case pass. One DB case is blocked:

`tests/test_control_schedule.py::test_fixed_control_sequence_ignores_all_performance`

**57 additional DB cases remain unexecuted.** Prior passes are deduplicated by
exact pytest node ID. The earlier 23514 fixture failure now has passing evidence;
it is retained in diagnostics but not counted as an unresolved application defect.
No failure was hidden or assertion weakened.

The controller stopped on the first native connection refusal during the call
phase of that existing control-schedule case. No SQLSTATE was returned; refusal
arrived after approximately 0.0448 seconds. No failed control-rule assertion was
demonstrated. No later batch, network retry, browser verification or fresh manual
review preparation was attempted after refusal.

Across recorded controlled attempts: **738 connection attempts, 737 successful,
one refused, local high-water four, zero tracked active connections at every run
exit**. High-water four includes deliberate three-request concurrency plus fixture
ownership. Successful establishment latency median 0.1003 s, p95 0.1182 s, maximum
0.4255 s. These are local instrumented connection counts, not pooler/global server
utilization. The refusal occurred December 11 at 04:57:37 UTC (December 10 at
11:57:37 PM EST); provider-side pooler/log comparison remains recommended. The
historical infrastructure root cause remains unresolved. No pooling, routing,
credential, TLS or retry architecture change was introduced.

Of 28 namespaces created across the attempts (including the corrected-fixture
rerun), **26 are independently confirmed absent**. The final failed batch's two
schemas have **drop_committed** from held fixture-owner cleanup, but their final
absence is **not independently verified**, because the runner deliberately does
not create another connection after refusal. Its preflight preserved seven
existing review namespaces. No unrelated schema was removed or claimed as owned.

Private evidence/remaining exact node list:
`/private/tmp/phishsense-session-correction/distinct_status.json` and adjacent
controlled-run logs/manifests. These are private TEST artifacts, not release files.
The failed batch's private diagnostic manifest identifies only its two owned
schemas; ownership must be established before considering any cleanup.

### Safe resumption order

1. Once TEST connectivity is restored, perform the existing guarded read-only
   inventory. Independently compare the final two owned names and preserve all
   unrelated/pre-existing namespaces; do not delete unidentified objects.
2. Rerun the blocked control case individually, then the 57 remaining exact nodes
   in controlled small batches with diagnostics and stop-on-failure unchanged.
   Preserve the 26 distinct passes without counting them again.
3. When regression is complete, run the existing guarded browser verifier with
   `--registration-check --resume-check`; the latter restores the same session
   after an actual logout/login at response five. These new browser checks have
   been implemented but have **not** yet been executed for this correction.
4. Prepare a fresh owned review schema and enroll one synthetic learner per group
   using the existing TEST CLI. Run `scripts/prepare_session_resume_review.py`
   separately per group with `--state`, `--group`, `--output`. It refuses existing
   history, uses real routes for two answers and verifies logout/login row equality.
   This helper has not yet been executed; no manual accounts were created here.
5. Launch the guarded review server on port 5010, verify HTTP 200, then provide
   the private credential files and leave the corrected build running for manual
   acceptance. No production connection/migration is part of these steps.

The older six-phase visual-review server was stopped gracefully after the failure,
so it cannot be mistaken for the corrected runtime. Its schema, accounts and
completed results are retained. **There is currently no corrected manual-review
server ready to use**, no newly issued resume-review credentials, and no claim
that browser/manual acceptance has passed. The planned URL remains loopback
port 5010 only after a successful future launch.

All six UI refinement designs and evidence are preserved; their visual approval
is not revoked or reclassified as functional acceptance. VERSION remains 0.9.0.
The intended v0.9.1 release awaits completion/approval and explicit authorization;
nothing is staged, committed, pushed, tagged, deployed or migrated in production.

Final offline-only checks after the stop: **231 passed, 84 deliberately deselected,
1.41 s**; Python syntax, whitespace, configured-secret scan, unchanged VERSION
0.9.0 and empty staging index passed. No further database connection was attempted.

## Resumption checkpoint — December 11, 2026

This checkpoint supersedes the earlier blocked/no-server status, while retaining
that incident as historical evidence. See `DATABASE_CONNECTION_INVESTIGATION.md`
for the focused lifecycle/configuration audit, facts versus hypotheses and provider
log troubleshooting. No production connection was made or production data queried.

### Consolidated automated evidence

- **315 distinct passing tests: 231 offline + 84 database**, across recorded runs;
  no remaining blocked or unexecuted database cases. The previously blocked fixed
  control performance-independence case passed individually before continuation.
- Existing assertions initially revealed two approved-UI expectation mismatches:
  HTML points now use `1,250`, and achievement progress can contain zero-percent
  text independently of accuracy. Tests now require exact formatted points and
  scope the no-fabricated-score check to performance metrics, additionally asserting
  unknown accuracy/time/confidence placeholders. Numeric rewards, calculations and
  application behavior are unchanged. Later passing evidence supersedes failures.
- No new connection refusal occurred. Across 35 instrumented inventory/test/
  diagnostic processes: 1,490 successes/1,490 attempts, zero failures, 1,490 closures,
  high-water three and zero active at exits. This excludes subsequent browser,
  review preparation and final inventory. Historical root cause remains unresolved.
- All **90 regression-owned schemas**, including the earlier two leftovers and
  diagnostic reruns, were independently confirmed absent in final TEST inventory.
  All seven prior review namespaces remain intact. No unrelated schema was deleted.
- Guarded Chrome browser verification with `--registration-check --resume-check`
  passed for both conditions: actual logout/login after response five, same session,
  ten ordered responses, balanced/pair-safe scenarios, expected adaptive/control
  levels, persisted reasoning/confidence/time, metrics and rewards. Its owned schema
  was independently confirmed absent. Private evidence:
  `/private/tmp/phishsense-session-resume-browser-01/`.
- Axe checked 37 screen instances: zero reported violations, six incomplete checks.
  These do not replace manual accessibility/contrast verification; no individual
  outstanding VoiceOver or contrast check is marked passed.

Private consolidated nodes/measurements remain under
`/private/tmp/phishsense-session-correction/verified_distinct_status.json` and
`investigation_measurements.json`. Diagnostics and credentials are not release files.

### Corrected manual-review environment — intentionally running

URL: **http://127.0.0.1:5010/login** — verified HTTP 200.
Fresh owned TEST state (not production):
`<PRIVATE_REVIEW_DIRECTORY>/state.json`.
The legacy temporary-directory prefix comes from the existing guarded CLI, not a
change to milestone numbering. Prior visual-review data is preserved.

Credential-file locations were provided privately to the reviewer. Use the files
reported by the guarded enrollment CLI; no account identifiers, passwords or
machine-specific credential paths are part of these publication notes. Open the
appropriate local file in TextEdit without copying credentials into documentation.

Both credential files have mode 0600 inside a private directory. Both accounts have
one unfinished session, two real-route synthetic responses (one correct, one wrong),
100 points and fictional $90,000 remaining. Preparation independently checked
logout/login restores the same session and unchanged session/response/decision/reward
rows. No historical participant or earlier review account was seeded or altered.

### Manual acceptance — not yet performed for this correction

1. Use separate browser profiles/private windows for the two accounts. Login, open
   dashboard and Resume Training. Capture progress 2/10 and current rewards.
2. Refresh; return dashboard → Resume Training repeatedly. Confirm the same third
   email remains next and no extra unfinished row appears in Training History.
3. Logout using the existing confirmation, login again, Resume Training. Confirm
   2/10, the same next email, unchanged recorded answers/reasoning/confidence and
   unchanged points/budget. An unsubmitted draft/timer is not a saved response.
4. Open a second tab in the same profile, visit training in both, refresh and return
   from dashboard. Confirm one session. Submit the next answer once; if the other
   tab has a stale form, rejection/reload rather than a duplicate response is expected.
5. Finish the ten-response session in order, including classification, reasoning,
   confidence and feedback. Confirm results/history show one completed session and
   rewards are not duplicated on refresh. Initial five remain intermediate; adaptive
   decisions use original thresholds and control keeps I,I,I,I,I,E,H,I,E,H.
6. Use the protected explicit new-session action after completion. Confirm exactly
   one new unfinished session; returning from an older completed tab resumes it.
7. Repeat persistence checks for the other group. Capture dashboard, resumed inbox,
   history and final results. Automated concurrency evidence supplements, rather
   than substitutes for, this manual review.

The server is intentionally left running. After manual approval and an explicit cleanup decision, set REVIEW_STATE to the private CLI state path, then stop it with
Ctrl-C in its serving terminal, then explicitly clean only this owned review state:

```sh
.venv/bin/python scripts/manage_participants.py cleanup --state "$REVIEW_STATE"
.venv/bin/python scripts/validate_milestone6.py --inventory-only
```

Do not run cleanup while review is ongoing. Preserve older review schemas. No
release action is authorized. VERSION stays 0.9.0; intended v0.9.1 remains subject
to manual approval and explicit release authorization.

Final offline recheck after the two presentation-expectation updates: **231 passed,
84 deliberately deselected, 1.40 s** with native connections prohibited. Python
syntax, whitespace and configured-secret scans passed; staging index remains empty.
No approved UI, connection-management implementation or application version was
changed during this investigation.


## User manual acceptance — December 11, 2026

The user explicitly reported completing **all 18 manual session-persistence checks
across experimental and control accounts**, with all checks passed, and approved
the correction. This supersedes earlier pending-manual-acceptance checkpoints.
It is functional acceptance of session persistence, not an inferred accessibility,
VoiceOver, contrast or full WCAG signoff. All six UI designs remain approved.
The review environment is retained; no schema cleanup or server shutdown is claimed
for this acceptance step. No production, version or Git publication action occurred.


## Authorized source release checkpoint — v0.9.1

The user has now authorized the supplemental source release. VERSION is 0.9.1;
earlier 0.9.0/pending-release statements are historical preparation checkpoints.
All six approved UI phases, 315 distinct automated passes, 18/18 accepted manual
persistence checks, browser evidence and targeted contrast measurements are
preserved. Human accessibility limitations and the unresolved intermittent refusal
remain documented. The TEST review environment is preserved; no production access,
migration or deployment is part of this source release. See V091_RELEASE_READINESS.md.
