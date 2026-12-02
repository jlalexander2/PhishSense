# Milestone 7 — Final Integration and Validation

Status: v0.7.0 release preparation. T31–T35 have implementation and automated
passing evidence across recorded runs. The user reports successful manual browser
verification of the gamification functionality they tested; no itemized list was
supplied, so unperformed/unspecified checklist items remain unconfirmed. Production
migration/deployment is not authorized. Earlier version/authorization statements
below are historical checkpoints superseded by the final release record.

## Scope and approved interpretation

Implements T31–T35 only. Expandable attachment inspection (T50), participant
management, standardized assessments, researcher reporting and other future
milestone features are excluded.

The user confirmed that only **reward-enabled** history counts for cumulative
achievements and that Getting Stronger compares with the previous completed
reward-enabled session. Earlier sessions/responses do not earn retroactive
points, badges or penalties. New enrollment occurs only at new-session creation;
resuming any old session does not enroll or alter it.

## T31 — Persistent achievements

| Code | Badge | Eligibility under gamification-v1 |
|---|---|---|
| first_defense | First Line of Defense | First completed eligible session |
| phishing_detective | Phishing Detective | Ten correct phishing responses cumulatively |
| trusted_inbox | Trusted Inbox | Ten correct legitimate responses cumulatively |
| perfect_defense | Perfect Defense | Ten correct answers in a completed session |
| sharp_eye | Sharp Eye | Five consecutive correct responses in one session |
| getting_stronger | Getting Stronger | At least 20 percentage points more accurate than previous completed eligible session |
| dedicated_defender | Dedicated Defender | Five completed eligible sessions |
| corporate_guardian | Corporate Guardian | Completed session with no fictional budget loss |

Achievements use a primary key of (user_id,achievement_code), persist across
sessions, and retain the rule version, triggering session and UTC timestamp.
Progress is displayed for locked badges. Getting Stronger shows the latest
eligible accuracy change; its progress need not be monotonic. Earned badges stay
earned even if later performance declines. Perfect Defense and Corporate Guardian
coincide under the approved v1 loss rules; both are awarded as specified.

## T32 — Points

Correct phishing: 100. Correct legitimate: 100. Incorrect: zero.
Completion bonus: 250 once per eligible completed ten-item session.
A perfect session earns 1,250. Points from eligible responses accrue immediately
and persist across sessions. There are no speed/confidence bonuses, difficulty
multipliers or competitive leaderboards.

## T33 — Fictional company budget

Each newly enrolled session starts at $100,000. Correct answers lose nothing;
missed phishing loses $10,000; false alarms lose $2,500. Resuming does not reset
funds. Financial values are explicitly educational, fictional and have no real
monetary consequences. They are not estimates of actual incident costs.

Feedback explains the fictional organizational consequence after submission,
shows response points, completion bonus when applicable, remaining budget and new
badges. Dashboard and results show stored session totals and financial outcomes.
Under a balanced ten-email session, all incorrect answers yield a $37,500 final
fictional budget and 250 participation/completion points. No financial values
feed classification or difficulty decisions.

## T34 — Dashboard and presentation

The existing dashboard statistics, navigation and optimized dashboard_summary
remain intact. Gamification adds accumulated points, eight earned/locked badges,
textual status/progress, the latest in-progress eligible session budget, and the
latest five completed reward-session summaries. Results show session points and
financial outcomes. Older detailed results remain unchanged.

Gamification reads return aggregate scalars, at most eight earned badge rows,
two recent accuracy records, one active session and five completed sessions.
They do not load reasoning or full historical response dictionaries. Counts of
financial events use the indexed per-session ledger. Native progress controls,
textual Earned/Locked labels, table headings, readable contrast and visible focus
styles avoid relying only on color. No JavaScript or attachment functionality
was added. Manual keyboard/screen-reader/browser review remains required.

## T35 — Independence, transactions and duplicate protection

`gamification.py` is separate from adaptive.py. It reads saved binary correctness
and the saved answer to reconstruct the original expected class, rather than
trusting client-supplied points, funds, confidence or scenario difficulty. A
receipt snapshots that expected class and the applied values. It imports no
adaptive evaluator and has no group-specific reward branch.

The existing response transaction now performs: validate/lock original session,
insert original response, record reward, run unchanged adaptive evaluation,
complete original session if eligible, finalize bonus/badges, then commit once.
Response timing is calculated before reward processing, retaining its existing
meaning. Any failure rolls back response, reward, decision and completion together.

A learner row lock serializes reward changes across concurrent sessions; the
session reward row is locked as well. Response receipts have a primary key on
response_id. Completion is guarded by a null completion marker, verified ten
receipts/distinct scenarios, and the original completed session. Badges use
ON CONFLICT DO NOTHING and their unique user/code key. Refreshing read-only
pages writes nothing. Duplicate POSTs retain existing CSRF/order rejection;
service replays also cannot duplicate rewards, bonuses or penalties.

Both research groups have identical amounts, badge criteria and interface. The
control plan remains predetermined; the five-response experimental thresholds,
classification, confidence, recorded reasoning, ten-item ordering, pair exclusion,
quotas and group snapshots are unchanged. Old/new reward cohorts can be
identified by ledger presence and gamification rules_version; study analysis must
not silently pool old non-gamified sessions as equivalent exposures. Gamification
may influence learner behavior, but is not used as an algorithm input.

## Database changes — not applied to production

`migrations/006_gamification.sql` is additive and included in schema.sql for empty
new installations. Existing installations require separately approved application
of that migration; the app never runs it automatically.

- Composite unique keys on existing session/user and response/session identifiers
  support foreign keys without changing any existing row values.
- `gamification_sessions`: owner/session, rules version, starting/remaining funds,
  response points, completion bonus, counts, session-local streaks and timestamps.
- `gamification_responses`: one immutable receipt per response, expected class,
  correctness, points, loss and before/after budget; composite response/session FK.
- `learner_achievements`: one award per user/code, source session and version.
- Checks enforce binary classes, point/loss amounts, budget arithmetic/range,
  count/streak consistency and completion-bonus consistency. New tables have RLS.
- User/session and response/session composite FKs prevent cross-owner/session
  associations. Backend role grants/policies require review before deployment.

Only generated isolated TEST schemas receive this DDL during validation. No
normal public application table is migrated or backfilled. If the three reward
tables are absent in the active schema, the app preserves existing training and
shows rewards as not enabled. A partial/mismatched schema is not an invitation
to auto-migrate. Production activation requires explicit approval and a controlled
rollout; active historical sessions remain non-gamified.

## Validation record

**Latest checkpoint (December 1, 2026): all 211 distinct collected cases have
passing evidence across recorded runs: 145 offline plus 66 database cases.**
The prior 24 pending/blocked DB cases all passed in controlled runs. No current
failed, blocked or unexecuted automated case remains in the evidence ledger.
This is not a claim of a single full-suite invocation. Manual browser verification
remains pending; the earlier refusal root cause is unresolved. Detailed current
results follow at the end; intermediate records below remain historical.


Earlier checkpoint: **193 cases**. Evidence for the final assertions consisted of
**155 distinct passing cases**, **one connection-blocked setup case**, and
**37 database cases unexecuted or pending strengthened-assertion rerun**. There is
no complete 193-case pass and no skipped case is claimed. No known unresolved
application assertion failure remains in the executed cases.

| Run | Outcome |
|---|---|
| Pure reward/badge boundaries | 20 passed, 10 DB cases deselected, 0.11 s |
| Initial persistence/isolation/improvement/constraint DB batch | 4 passed, 25.52 s |
| Both groups × good/poor full workflows, migration-absent compatibility, streak/legacy | 6 passed, 80.74 s |
| Reward UI escaping/accessibility structure | 2 passed, 0.11 s |
| Original adaptive/control/presentation/target guards | 57 passed, 98.70 s |
| Content/opaque-reference/review/performance batch | 24 passed, 1 setup connection error, 54.31 s; stopped |
| Initial whole offline subset | 125 passed, 2 legacy test-double errors |
| Final whole offline subset after updating the isolated mock | 127 passed, 66 DB cases deliberately deselected, 0.34 s |
| Chrome hostile-content smoke check | Passed; no executable injected content or unsafe-resource requests |
| Compilation and whitespace checks | Passed |

Counts overlap. Of 66 DB-dependent cases, 28 have current passing evidence,
one is blocked, and 37 remain unexecuted/pending. All 127 non-DB cases passed.
The new gamification/UI modules contain 32 cases: 30 have current passing
evidence. Two DB tests had passed earlier versions but gained additional checks
for penalty replay/resume and invalid ledger amounts after that run; those
strengthened cases are explicitly pending, not counted as fully verified.

The blocked case is
`tests/test_performance.py::test_empty_views_and_start_action_security` during
fixture setup at tests/test_database.py line 58, before schema creation or app
execution: OperationalError, SQLSTATE None, category connection refused. The
runner's final fresh connection also refused. Database tests stopped without
retry. This is an infrastructure interruption, not an application assertion.
The separate offline errors were KeyError in an old MagicMock that did not model
the new optional reward-summary dependency. Its historical/non-reward fixture now
explicitly returns no reward summary; all offline cases then passed. Real reward
lookups were exercised separately by the full handler workflows.

A single subsequent read-only diagnostic reauthenticated with verified TLS to
the distinct TEST project and confirmed **zero automated test schemas**. Completed
batches also confirmed cleanup; unrelated review/manual schemas were preserved.
No production connection, production hash snapshot or schema migration was used.
The intermittent refusal root cause remains unresolved; successful subsequent
read-only authentication is not proof of a fix.

The new loopback-only manual-review launcher is compile-checked but has not been
started or live-browser validated because DB validation is paused. Do not use
the older review launcher for this scope: it reads production as its scenario
source. Do not rerun or silently count older milestone passes for this build.

## Manual verification after automated validation

Use a fresh approved disposable-only review process and synthetic accounts. Do
not use the normal production-connected application or reuse/reset old records.

1. Confirm both groups see identical dashboard reward sections and eight locked
   badges initially; quotas/future answers remain hidden.
2. Answer one correctly and inspect 100 points/no fictional loss. Submit a missed
   phishing and a false alarm in separate eligible cases; inspect $10,000/$2,500
   fictional consequences, explanation and visible disclaimer.
3. Reload/back/replay, leave and resume the same session; verify no duplicate
   event and preserved budget. Start another session; only its budget resets.
4. Complete a perfect session: 1,250 points, $100,000 remaining, First Line of
   Defense, Perfect Defense, Sharp Eye and Corporate Guardian.
5. Use only prepared synthetic eligible sessions for cumulative 10/10, five-session
   and +20-point improvement badges; verify one persistent award per badge.
6. Compare experimental good/poor difficulty progression and control's unchanged
   I,I,I,I,I,E,H,I,E,H, ten emails, 5/5 balance and pair exclusions.
7. Verify session results, recent financial table, keyboard focus, progress labels,
   narrow-screen layout, contrast and screen-reader announcements. Check a
   second account cannot see the first account's totals, badges or session funds.
8. Confirm historical and migration-absent behavior: no retroactive awards or
   penalties and unchanged legacy results. No production migration is approved.


## Safe future browser-review command

Only after TEST connectivity is verified and the outstanding database validation is reviewed:

```bash
.venv/bin/python scripts/serve_milestone7_review.py --port 5009
```

This loads scenarios from local JSON, creates a fresh empty review namespace in
TEST, and seeds only two synthetic group accounts. There is no production query,
extra researcher/admin route, migration of an existing schema or existing-account
copy. The script prints the login URL and path to a private accounts file, never
passwords. Use separate browser profiles at http://127.0.0.1:5009/login. Its cookie
name/key are isolated; local HTTP synthetic cookies are not Secure, while database
TLS remains verify-full. Stop with Ctrl-C for own-schema cleanup; avoid force-kill.
The private state file identifies only this run's namespace if cleanup is
interrupted. Never drop unrelated namespaces or reset older test accounts.

The launcher remains compile-checked only; it has not been started or live-tested because connectivity failed again. Manual five-session/cumulative
badge demonstrations can use synthetic walkthroughs or the automated fixture
proofs; no privileged fixture-editing UI or participant-administration feature
has been added.

## Pending database node IDs for resumption

Historical resumption list (superseded by the dated verification update below when completed):
`tests/test_performance.py::test_empty_views_and_start_action_security` was separately blocked.

```text
tests/test_balanced_selection.py::test_balanced_full_workflow[experimental-poor-beginner]
tests/test_balanced_selection.py::test_balanced_full_workflow[experimental-maintain-intermediate]
tests/test_balanced_selection.py::test_balanced_full_workflow[experimental-strong-advanced]
tests/test_balanced_selection.py::test_balanced_full_workflow[control-poor-None]
tests/test_balanced_selection.py::test_balanced_full_workflow[control-strong-None]
tests/test_balanced_selection.py::test_old_sessions_resume_without_rebalancing_or_historical_edits[rules-v1]
tests/test_balanced_selection.py::test_old_sessions_resume_without_rebalancing_or_historical_edits[rules-v2-ordered-control]
tests/test_balanced_selection.py::test_old_sessions_resume_without_rebalancing_or_historical_edits[rules-v3-pair-exclusion]
tests/test_balanced_selection.py::test_new_protocol_inventory_loss_preserves_balanced_fallback
tests/test_balanced_selection.py::test_control_connection_never_reads_performance_and_repeated_plan_same
tests/test_balanced_selection.py::test_wrong_baseline_mix_rejected_server_side_before_response
tests/test_balanced_selection.py::test_completed_historical_results_unchanged_when_new_plan_is_selected
tests/test_dashboard_memory.py::test_dashboard_summary_empty_legacy_partial_foreign_and_tied_sessions
tests/test_dashboard_memory.py::test_dashboard_time_cursor_is_bounded_and_contains_only_needed_values
tests/test_database.py::test_workflow
tests/test_database.py::test_constraints_and_rollback
tests/test_database.py::test_sqlite_migration
tests/test_database.py::test_response_time_precision
tests/test_gamification.py::test_losses_streak_reset_account_isolation_and_no_historical_backfill
tests/test_gamification.py::test_atomic_rollback_and_database_constraints
tests/test_matched_pairs.py::test_pair_selection_and_metadata_import
tests/test_matched_pairs.py::test_full_pair_aware_workflow[experimental]
tests/test_matched_pairs.py::test_full_pair_aware_workflow[control]
tests/test_matched_pairs.py::test_pair_conflict_blocks_control_instead_of_shortening
tests/test_matched_pairs.py::test_old_session_cannot_select_newly_introduced_content
tests/test_matched_pairs.py::test_server_rejects_conflicting_persisted_selection
tests/test_milestone6.py::test_dashboard_own_completed_metrics_and_no_writes
tests/test_milestone6.py::test_dashboard_empty_state_no_invented_score
tests/test_milestone6.py::test_unsafe_email_and_reasoning_remain_inert
tests/test_milestone6.py::test_login_parameterization_session_rotation_and_logout
tests/test_milestone6.py::test_cross_learner_training_cookie_cannot_read_or_write
tests/test_milestone6.py::test_partial_block_has_no_decision_and_short_target_keeps_plan
tests/test_milestone6.py::test_too_small_baseline_cannot_create_partial_session
tests/test_mistakes.py::test_learner_isolation_across_sessions_and_assessment_exclusion[experimental]
tests/test_mistakes.py::test_learner_isolation_across_sessions_and_assessment_exclusion[control]
tests/test_mistakes.py::test_summary_route_is_read_only_authenticated_and_self_only
tests/test_performance.py::test_tenth_response_completes_before_inbox_and_allows_next_session
```


## Manual browser verification runbook (December 1, 2026)

Run from the project root, after reviewing the latest automated status below:

```bash
cd /path/to/PhishSense
.venv/bin/python scripts/serve_milestone7_review.py --port 5009
```

Do not export DATABASE_URL to TEST manually: the launcher verifies project
separation first and routes its own process internally. Keep .env private.
The launcher requires an explicit distinct TEST_DATABASE_URL, verified database
TLS, and creates only its own UUID review schema. It seeds the local refined
27-scenario corpus and two new synthetic accounts; no production copy is used.
Open the printed private accounts.txt path locally to obtain the generated
password. Accounts are m7_adaptive@example.invalid and
m7_control@example.invalid. Do not include passwords in screenshots.

Use separate browser profiles at http://127.0.0.1:5009/login. The following
checks remain manual until the reviewer records their observations:

- [ ] Both accounts initially show zero points and eight locked badges, with
  descriptions and accessible progress; neither can see the other's records.
- [ ] Correct phishing and legitimate responses each give 100 points and no loss.
  Reasoning/confidence validation and immediate educational feedback still work.
- [ ] A missed phishing response costs $10,000; a false alarm costs $2,500;
  neither earns response points. All amounts visibly say fictional, with no
  real-world money or estimated actual loss implied.
- [ ] Refresh, browser back, duplicate submit, logout/login and session resume
  do not repeat points, penalties or badges; remaining funds persist.
- [ ] Five consecutive correct answers earn Sharp Eye; an incorrect answer
  breaks the streak and streaks do not carry across sessions.
- [ ] A perfect completed session earns 1,250 points and retains $100,000;
  First Line of Defense, Perfect Defense and Corporate Guardian are awarded.
- [ ] A new session starts with $100,000 while accumulated points/badges persist.
  Results, active budget and five recent completed-session financial summaries
  agree. Reopening results does not repeat the 250 completion points.
- [ ] Across eligible sessions, ten correct phishing earn Phishing Detective;
  ten correct legitimate earn Trusted Inbox; five completed sessions earn
  Dedicated Defender. Each badge appears only once.
- [ ] Getting Stronger compares completed eligible sessions: 50% then 70%
  qualifies; 50% then 60% does not. Use fresh disposable runs if both boundary
  demonstrations are needed. Do not edit records to force awards.
- [ ] Experimental: five intermediate responses precede the approved adaptive
  decision. Control: I,I,I,I,I,E,H,I,E,H remains fixed regardless of mistakes.
  Both finish ten emails with sequential enforcement, 5/5 classification
  balance and matched-pair exclusion. Quotas and future answers stay hidden.
- [ ] Keyboard navigation, focus, badge text/progress, narrow-screen layout and
  screen-reader output remain usable. Static attachments remain inert; no
  expandable attachment feature is introduced here.

Synthetic accounts start empty; cumulative badge demonstrations require multiple
sessions. Automated fixtures cover these boundaries, but do not substitute for
observed browser usability. Historical exclusion and migration-absent behavior
are automated checks; never use a production account to demonstrate them.

For safe shutdown, return to the launch terminal and press Ctrl-C once. Wait
for process exit, then open the same private directory's cleanup.txt: it should
confirm that only this run's schema was removed. Restarting the launcher creates
fresh accounts/data; no reset command is required. If cleanup.txt is absent or
an error is reported, preserve state.json, stop, and request target-verified
cleanup of only that named schema. Never drop all review/test schemas, force-kill
the process, paste credentials, or run cleanup against production. Once cleanup
is confirmed and evidence is saved, the private generated accounts file may be
deleted locally. No application server connected to production is restarted.


## Verification update — December 1, 2026

**Status: implementation retained locally; database verification and manual
browser verification remain incomplete. No production activation is approved.**

### Connection evidence and safeguards

The restricted-network attempt failed during DNS lookup (gaierror), before any
connection. The authorized network-enabled guarded run then authenticated to the
explicitly distinct TEST Supabase project with verify-full TLS. DNS returned
three addresses; PostgreSQL activity was 15. The configured endpoint is a
Supabase pooler on port 5432, consistent with session pooling. No endpoint,
password, connection URL or secret was printed. Separation is checked before
DATABASE_URL is overridden inside the runner; actual psycopg connections are
restricted by project, hostname, user, database and port, with routing overrides
blocked. No production connection is made and no fallback exists.

The full sequential suite then stopped after **51 passed, 1 failed in 233.25 s**.
The failed case was `tests/test_database.py::test_workflow`: OperationalError,
SQLSTATE None, category connection refused, while opening a connection at test
line 107 (response verification), via fixture connect line 53. This was not an
assertion mismatch. The runner's subsequent cleanup-check connection also
refused. No teardown error was reported. A single separate read-only diagnostic
resolved three DNS addresses but also received connection refusal; it could not
query max_connections or remaining schemas. Database operations then stopped;
no automatic retries, credential edits or TLS downgrades were attempted.

Confirmed: DNS resolution and verified authentication worked initially; fresh
connections later refused before SQL. The earlier Milestone 6 failure had the
same category. Deliberate SQLSTATE 23505/23514/23503 integrity-test errors do not
explain this connection-establishment failure. The tests run sequentially and
close context-managed connections; no exhaustion diagnosis is established from
that alone. PostgreSQL activity is not the pooler client count or its actual
limit. No too-many-clients SQLSTATE was reported.

Possible, unconfirmed causes: transient pooler/address availability, pooler
client/backend admission limits during repeated connection churn, service
maintenance, or local network/VPN/firewall behavior. There is no provider-side
telemetry here establishing a root cause. Before another run, correlate the
failure window with TEST pooler logs/limits and maintenance events, and check
address reachability from the same network. Share only sanitized timestamps and
error categories with Supabase support if needed. Do not assume changing
credentials, weakening TLS or switching to production would fix it.

### Updated case accounting

The corpus is still 193 cases. Across unchanged-code runs, **169 distinct cases
have passing evidence** (127 offline + 42 DB). **Two DB cases are blocked** and
**22 DB cases remain pending**. These are evidence counts across runs, not a
claim of one successful full-suite run. No skips occurred in the latest run;
the stopped remainder was unexecuted, not skipped. No unresolved application
assertion defect was observed in this run.

Previously pending cases now passing:

- `tests/test_balanced_selection.py::test_balanced_full_workflow[experimental-poor-beginner]`
- `tests/test_balanced_selection.py::test_balanced_full_workflow[experimental-maintain-intermediate]`
- `tests/test_balanced_selection.py::test_balanced_full_workflow[experimental-strong-advanced]`
- `tests/test_balanced_selection.py::test_balanced_full_workflow[control-poor-None]`
- `tests/test_balanced_selection.py::test_balanced_full_workflow[control-strong-None]`
- `tests/test_balanced_selection.py::test_old_sessions_resume_without_rebalancing_or_historical_edits[rules-v1]`
- `tests/test_balanced_selection.py::test_old_sessions_resume_without_rebalancing_or_historical_edits[rules-v2-ordered-control]`
- `tests/test_balanced_selection.py::test_old_sessions_resume_without_rebalancing_or_historical_edits[rules-v3-pair-exclusion]`
- `tests/test_balanced_selection.py::test_new_protocol_inventory_loss_preserves_balanced_fallback`
- `tests/test_balanced_selection.py::test_control_connection_never_reads_performance_and_repeated_plan_same`
- `tests/test_balanced_selection.py::test_wrong_baseline_mix_rejected_server_side_before_response`
- `tests/test_balanced_selection.py::test_completed_historical_results_unchanged_when_new_plan_is_selected`
- `tests/test_dashboard_memory.py::test_dashboard_summary_empty_legacy_partial_foreign_and_tied_sessions`
- `tests/test_dashboard_memory.py::test_dashboard_time_cursor_is_bounded_and_contains_only_needed_values`

Blocked:

- `tests/test_database.py::test_workflow` — newly interrupted by connection refusal.
- `tests/test_performance.py::test_empty_views_and_start_action_security` — prior
  connection-blocked case, not reached in this run.

Still pending (including both strengthened reward tests):

- `tests/test_database.py::test_constraints_and_rollback`
- `tests/test_database.py::test_sqlite_migration`
- `tests/test_database.py::test_response_time_precision`
- `tests/test_gamification.py::test_losses_streak_reset_account_isolation_and_no_historical_backfill`
- `tests/test_gamification.py::test_atomic_rollback_and_database_constraints`
- `tests/test_matched_pairs.py::test_pair_selection_and_metadata_import`
- `tests/test_matched_pairs.py::test_full_pair_aware_workflow[experimental]`
- `tests/test_matched_pairs.py::test_full_pair_aware_workflow[control]`
- `tests/test_matched_pairs.py::test_pair_conflict_blocks_control_instead_of_shortening`
- `tests/test_matched_pairs.py::test_old_session_cannot_select_newly_introduced_content`
- `tests/test_matched_pairs.py::test_server_rejects_conflicting_persisted_selection`
- `tests/test_milestone6.py::test_dashboard_own_completed_metrics_and_no_writes`
- `tests/test_milestone6.py::test_dashboard_empty_state_no_invented_score`
- `tests/test_milestone6.py::test_unsafe_email_and_reasoning_remain_inert`
- `tests/test_milestone6.py::test_login_parameterization_session_rotation_and_logout`
- `tests/test_milestone6.py::test_cross_learner_training_cookie_cannot_read_or_write`
- `tests/test_milestone6.py::test_partial_block_has_no_decision_and_short_target_keeps_plan`
- `tests/test_milestone6.py::test_too_small_baseline_cannot_create_partial_session`
- `tests/test_mistakes.py::test_learner_isolation_across_sessions_and_assessment_exclusion[experimental]`
- `tests/test_mistakes.py::test_learner_isolation_across_sessions_and_assessment_exclusion[control]`
- `tests/test_mistakes.py::test_summary_route_is_read_only_authenticated_and_self_only`
- `tests/test_performance.py::test_tenth_response_completes_before_inbox_and_allows_next_session`

### Integrity, research behavior and cleanup

All three experimental difficulty outcomes and both control performance outcomes
passed balanced full-workflow tests. Historical protocol resume/preservation,
completed historical results, fixed control scheduling and fallback checks
passed. Both dashboard-memory tests passed, including numerical equivalence to
history semantics and the bounded response-time cursor. Source comparison with
v0.6.0 confirms adaptive.py, database.py, email_presentation.py, participant_refs.py
and VERSION are unchanged; existing performance.py functions are AST-identical,
with the prior dashboard optimization preserved. Reward hooks remain isolated
from classification calculations and adaptive inputs.

schema.sql is exactly the prior schema plus migration 006. Each created fixture
therefore includes the three reward tables and their constraints, composite
relationships and RLS definitions. Earlier reward tests verified persistence,
rollback, duplicate protection, both groups, no historical enrollment and
migration-absent compatibility. The strengthened penalty replay/resume and
invalid receipt amount assertions were not reached today, so they remain
pending. No claim is made that those latest assertions or every migration
constraint have been freshly revalidated. No existing production migration or
historical record was modified; production was not connected to at all.

Fixture owner connections retain responsibility for dropping their own schema,
and no teardown error was reported. However, the final fresh schema inventory
could not connect: **current cleanup is unverified**. The earlier zero-schema
inventory is historical, not evidence of today's state. Before resuming tests,
read-only inventory must identify current leftovers; remove only schemas proven
to belong to this run with explicit scope, never unrelated manual namespaces.

The test-only browser launcher is prepared and compile-checked, but not live
started or verified. The runbook above is conditional on restored TEST access;
manual verification has not begun. Production migrations, commits, staging,
pushes, tags, deployment and version changes were not performed. VERSION remains
0.6.0. Memory profiling/evidence and other pre-existing local changes are retained.


## Static connection-management audit — December 1, 2026

Scope: source inspection and local configuration parsing only. No DNS lookup,
TCP probe, database connection, test execution or application connection-management
change was made during this audit. Values of secrets/endpoints were not printed.
The TEST URL parses as a shared Supabase pooler endpoint on port 5432 (session
mode), with a project identity distinct from DATABASE_URL. Reachability is not
reverified. Current evidence remains 169 passing / 2 connection-blocked / 22
pending; current temporary-schema cleanup remains unverified.

### Ownership and cleanup findings

| Path | Finding |
|---|---|
| database.py:get_db_connection | Creates a fresh psycopg connection on every call; no local connection pool. Certificate/hostname verification is forced, timeout 10 s, automatic prepared statements disabled. Two SET statements and a commit initialize each connection. Initialization SQL exceptions close the connection; connect failures never return a connection to callers. |
| app.py database-backed routes | Each acquired connection has a try/finally close, including early returns, validation rejection after acquisition, SQL exceptions and template-independent data retrieval. Successful writes commit explicitly; failed/uncommitted work is discarded on close. No obvious normal-route retained connection was found. |
| Read routes | Dashboard, login, results, history, mistakes and read-only training paths generally close with a transaction open rather than explicitly rolling it back. This does not commit changes or imply a leaked client, but explicit transaction termination may reduce middleware backend discard/churn. Requires review, not an established cause of refusal. |
| Training POST | Response, reward ledger, adaptive evaluation, completion and bonus share the existing request connection and final commit. Exceptions before commit discard all uncommitted work on close. Gamification/adaptive/performance/mistake helpers accept caller-owned connections; they do not open new ones. |
| Import/migration | import_scenarios owns/commits/rolls back/closes only connections it creates; injected connections remain caller-owned. migrate_sqlite wraps the PostgreSQL target in a psycopg context manager and source in read-only SQLite mode. Cursor/COPY scopes are bounded. |
| Dashboard memory cursor | Named dashboard_response_times cursor is scoped within the request transaction and closes before its connection. The 128-row streaming optimization is preserved; it does not create extra connections. |
| tests/test_database.py:postgres | Default function scope: a fresh UUID schema per DB test, one held owner connection, one initial schema-loading connection, plus each subsequent factory call. Owner try/finally drops its own schema on ordinary test/setup errors after schema creation. Context-managed factory users close on normal and exceptional exit. |
| Confirmed fixture exception hole | Its connect() obtains a connection and executes SET search_path without try/except close. If that SET fails before returning, callers cannot enter their context manager; closure depends on object disposal rather than guaranteed cleanup. The current refusal occurred inside psycopg.connect, not this SET, so this hole is not proven causal. New M7/profile launchers already close explicitly on this failure path. |
| Owner/cleanup limitations | An owner connection holds one pooler client/backend per active fixture even while idle. Holding it improves cleanup independence from new handshakes, but cannot survive a dead owner socket. DROP/commit failure can leave a schema and can obscure the original failure; abrupt process death also prevents finally. CREATE/commit occurs just before the cleanup try block, so uncertain commit outcomes require inventory rather than assuming absence. |
| validate_milestone6.py | Guards actual connections to the distinct TEST target and runs sequentially with -x. Uses one preflight and one final inventory connection. Final inventory needs a new handshake (previously refused), is not protected by an outer finally, and exceptions can bypass its cleanup report. Ordinary pytest failures normally return a code, so they still attempt that inventory. No blind retry exists. |
| M7 browser/profile launchers | Hold an owner connection, use explicit TEST guards, close scoped-connection SET failures, and drop only their generated schema in finally. Long-lived owners can still disconnect; absence of cleanup.txt must remain an unresolved cleanup state. |
| Legacy tooling | validate_milestone5.py snapshots the normal DATABASE_URL; serve_scenario_review.py reads production scenarios; browser_e2e.py/recording_demo.py use normal URL setup/public snapshots and legacy cleanup assumptions. They are not approved TEST-only entrypoints for current verification. browser_e2e cleanup lists only five old tables and is not a complete M7 eight-table cleanup. Do not run them for this task. |

Psycopg 3 connection contexts commit on successful exit, roll back on exceptions,
and close. Explicit close without commit discards an open transaction; it is not
an implicit successful commit. See the official transaction documentation:
https://www.psycopg.org/psycopg3/docs/basic/transactions.html .

### Connection volume and compatibility

The suite currently has 66 DB-dependent cases, each with at least two fixture
connections: **132 fixture/setup connections minimum**, plus pre/postflight and
many requests/assertions. In test_workflow, each of ten emails opens at least
four connections (GET email, direct truth lookup, POST response, GET inbox),
before accounting for authentication/import/setup/final checks. Other workflows
call stored_plan once per response, adding another handshake each time. These
are static lower bounds, not measured totals or rates. High connection churn
is confirmed by design; exceeding a provider rate/client limit is not confirmed.
There is no current lifetime/open-count telemetry to establish a leak or peak.

Tests are sequential, not xdist-parallel. A usual fixture owner plus current
request uses roughly two live clients, but nested test contexts can exceed that;
other local servers and Supabase internal services are outside this estimate.
Fresh schema creation/DDL increases setup work and owner lifetime, while the
many per-request factory calls dominate handshake frequency in full workflows.

Session pooling fits the current persistent SET search_path/session settings,
row locks, transactions, repeatable-read dashboard and transaction-bound named
cursor. A direct endpoint may also fit, subject to TEST network reachability and
approval. Do not switch to transaction pooling as a quick fix: the session SET
statements are committed before later application transactions, and session
state is not a safe assumption across reassigned backends. SET LOCAL within
every explicit transaction would require a deliberate redesign and tests.
prepare_threshold=None addresses automatic prepared statements but does not
solve session-state compatibility. Keep verify-full and all target guards.

### Recommended corrective actions — proposed, not implemented

1. Close the fixture's new connection if SET search_path fails; retain its
   function-scoped schema isolation and all assertions. Add an offline injected
   SET-failure test proving close occurs and the original exception propagates.
2. Add independent read-only inventory before resuming DB tests, plus a durable
   run manifest containing only owned schema names and outcome metadata. Ensure
   final inventory/reporting runs in finally and distinguishes failed tests,
   failed teardown and unverified inventory. Never delete pre-existing schemas
   merely because they share a prefix; establish run ownership first.
3. Add opt-in TEST-only connection instrumentation to the guarded runner, not
   the production helper. Record UTC/monotonic timestamps, anonymous attempt ID,
   test node ID/phase, successful/failed connection attempts, connect latency,
   close time/lifetime, local active/high-water counts, transaction state on
   close and sanitized SQLSTATE/error category. Handle direct close AND context
   manager exit; do not accidentally bypass the guard or duplicate closes.
   Never record URLs, host/user strings, SQL, query parameters, credentials,
   repr(exception), account data or statement text. Preserve original exceptions.
4. Sample backend state/limits sparingly using a verified TEST-only monitoring
   connection. Aggregate by state/application label without query text, client
   addresses or usernames. Measure monitor overhead separately; local active
   clients and pg_stat_activity do not equal provider pooler admission counts.
   Add a non-sensitive run-specific application_name only after review.
5. After telemetry, consider explicit rollback on completed read-only and failed
   request paths before close. Review commit/rollback ownership carefully; do
   not replace application finally blocks with an auto-committing context that
   could commit partial writes on early return. No production change proposed
   for immediate application, and no pooling library is needed before evidence.
6. Reduce avoidable test-only lookup connections where the same verified fixture
   can read data safely, without retaining a transaction across application
   requests. Avoid an indiscriminate session-scoped DB fixture or single shared
   transaction: tests rely on independent commits, isolation and request locks.
   A bounded TEST-only pool is a later option requiring reset/search_path and
   close/ownership tests; it must not be introduced merely to hide failures.

### Controlled verification proposal — not executed

First authenticate once to the distinct TEST project with verify-full and
independently inventory test/review schemas using a read-only connection. Compare
with owned run manifests; current leftover state is unknown. Stop if this cannot
be verified. Do not automatically drop unexplained namespaces. Confirm provider
pooler logs and retain synthetic-only timestamps before any schema-changing run.

Then use the guarded runner, one batch at a time, no parallelism or automatic
retry, with existing assertions unchanged. Proposed order:

1. The two strengthened reward tests, individually (rollback/constraints, then
   penalty replay/resume/isolation/historical exclusion).
2. The two blocked cases, individually (test_database.py::test_workflow and
   test_performance.py::test_empty_views_and_start_action_security).
3. Remaining DB integrity/migration/precision cases, at most 2–4 cases per batch.
4. Matched-pair cases, then security/isolation cases, then mistakes/performance
   cases, each in small explicit node-ID batches.

Example conditional command (do not execute until cleanup is verified):

```bash
.venv/bin/python scripts/validate_milestone6.py tests/test_gamification.py::test_atomic_rollback_and_database_constraints
```

Record exact node IDs, source revision/local-diff identity, dependency versions,
UTC start/end, session-pooler mode, prior/after schema inventory, connection
counts/lifetimes/high-water, owner cleanup results and outcomes. Keep one fixed
explicit cooldown interval between batches (for example 60 seconds), documented
as a testing condition rather than a retry strategy. Stop on first connectivity
failure, preserve the manifest and exception category, and correlate provider
logs before attempting another batch. Smaller batches characterize conditions;
they do not establish a root-cause fix or justify calling the full suite passed.

### Provider logs to collect manually

In the **disposable TEST project**, open Logs/Logs Explorer (Studio may label this
under Observability). Select Pooler Logs / Supavisor (Shared Pooler), then Postgres
logs separately; select a fixed time range around the failure, with several
minutes before/after and a known timezone/UTC conversion. Search connection
rejection, client/backend limit, timeout, routing/worker and backend connection
errors. Look for max-client, worker_not_found, eaddrnotavail and maintenance
messages only as diagnostic categories, not assumed observed errors. Compare
client attempt timestamps with connection/disconnection events and relevant
Database/Infrastructure reports for connections and pooler settings.

Official sources:
- https://supabase.com/docs/guides/database/supavisor (Pooler Logs location/error categories)
- https://supabase.com/docs/guides/observability/logs (Studio log selection/time filters)
- https://supabase.com/docs/guides/database/connecting-to-postgres/pooling-and-limits

Dashboard labels can vary. PostgreSQL logs alone do not establish pooler client
admission behavior. Save only sanitized timestamps/error categories/counts;
redact identifiers, URLs, SQL text and account data. Absence of a log entry is not
proof of no connection failure. No remote log access or logging-configuration
changes were made by this audit.


## Approved TEST infrastructure corrections — December 1, 2026

Implemented locally without changing database.py, application transactions,
connection pooling, TLS configuration, adaptive rules, rewards or research data:

- tests/test_database.py now uses scoped_connection(), which explicitly closes
  a newly acquired connection if schema selection raises, preserves the original
  exception, and retains caller ownership on success. The fixture records schema
  creation intent, committed creation, committed drop or failed cleanup.
- test_diagnostics.py supplies private TEST-only diagnostics. Each runner creates
  a mode-0700 temporary directory, mode-0600 JSON-lines event log and atomic
  mode-0600 manifest. It records UTC/monotonic timestamps, test node/phase,
  attempts/success/failure, native connection latency, connection lifetime,
  active/high-water counts and transaction status before closure. Context exit
  retains psycopg commit/rollback behavior; repeated close is counted once.
  Exceptions retain their type/SQLSTATE and fixed categories only; messages,
  SQL, URLs, endpoints, usernames, passwords and participant data are not logged.
- scripts/validate_milestone6.py guards actual connections with explicit target
  checks, captures schema inventories, uses finally for final reporting, and
  distinguishes confirmed/incomplete/unverified cleanup. It does not open a new
  inventory connection after a recorded refusal. It restores outer diagnostic
  state after nested offline tests. No automatic retry was introduced.
- A private manifest contains only this run's generated schema names as owned
  entries; observed preexisting names are recorded separately as observations.
  The runner never removes preexisting/unidentified schemas. It stops database
  tests for unexplained automated-schema leftovers; unrelated review schemas
  are preserved and checked again after each batch.
- tests/test_connection_diagnostics.py adds 18 offline cases for success/failure
  closure, exception preservation, context/direct-close accounting, privacy and
  permissions, cleanup outcomes, finally reporting, no-refusal retry, namespace
  preservation, original identity scoping and nested-recorder restoration.

A first individual live attempt exposed a new runner environment-scoping defect:
DATABASE_URL remained TEST during pytest, causing the unchanged project-separation
check to reject setup with ValueError before any test schema was created. The
runner was corrected to override the URL only inside inventory calls. An offline
regression now verifies that fixture separation sees the original identity. The
subsequent individual test passed. This was a corrected infrastructure defect,
not a credential failure, application assertion defect or connection refusal.

Testing conditions: no production connection; explicit distinct TEST project;
shared session pooler/5432; verify-full TLS; sequential explicit node IDs; two
strengthened reward and two blocked cases individually, then five batches of four
pending cases; at least 60 seconds between completed database batches; stop on
first refusal; all original assertions retained. Diagnostic logs add local I/O
and cannot be treated as application performance benchmarks.


## Corrective-action validation results — December 1, 2026 (current)

**Automated evidence ledger: 211 distinct cases passing, zero unresolved failed,
blocked or unexecuted cases. Manual browser verification is still pending.**
This consists of 145 offline cases and 66 database cases with passing evidence
across the recorded runs. Today's 24 previously pending/blocked DB cases passed
in four individual runs plus five batches of four; the other 42 DB cases retain
the earlier passing evidence. We did not run a new single comprehensive suite.
No skips were reported; the offline-only invocation deliberately deselected 66
DB cases. The final offline run passed 145 in 0.32 s. The diagnostic/guard subset
passed 25 cases (18 newly added diagnostics cases plus seven existing guards).
The corrected runner setup error described above is resolved, not an outstanding
failure, and is retained in this report for transparency.

| Run | Outcome | Pytest duration | Connections / failures | Local high-water | Private run suffix |
|---|---|---|---|---|---|
| Strengthened rollback/constraints | 1 passed | 3.34 s | 12 / 0 | 2 | elf_hlam |
| Strengthened penalty/resume/history | 1 passed | 4.48 s | 5 / 0 | 2 | e2g4187c |
| Previously blocked full workflow | 1 passed | 18.19 s | 57 / 0 | 2 | dgoms66a |
| Previously blocked empty/start views | 1 passed | 3.86 s | 13 / 0 | 2 | b05nxzx4 |
| Controlled batch 1 | 4 passed | 6.11 s | 21 / 0 | 2 | d6f3z62u |
| Controlled batch 2 | 4 passed | 49.98 s | 159 / 0 | 2 | vdwjmu85 |
| Controlled batch 3 | 4 passed | 15.46 s | 41 / 0 | 2 | fwpc1j_m |
| Controlled batch 4 | 4 passed | 12.28 s | 34 / 0 | 2 | 2pdz_utb |
| Controlled batch 5 | 4 passed | 23.53 s | 77 / 0 | 2 | 0g34bhn0 |

Private artifacts for each row are under:
`/var/folders/1t/vkd7y9n56gx7x2gm60xm93jr0000gn/T/phishsense-db-run-<suffix>/`.
Each directory contains `manifest.json` and `connections.jsonl`. These remain
outside the repository with owner-only access; retain them privately if longer
retention is needed because OS temporary storage may be cleared. No credentials,
connection URLs, endpoint strings or participant information are included.

### Measured connection behavior

The nine successful test runs measured **419 attempts, 419 successful connections,
zero failed connection attempts, 419 recorded closures**, and final local active
count zero after every run. Each run's local high-water was two. Median native
connection establishment latency was **0.1038 s** (maximum **0.4489 s**); median
connection lifetime **0.1337 s** (maximum **22.7665 s**, including a fixture owner).
These figures exclude the separate inventory-only operations, browser launcher
and corrected setup-rejection attempt. Events cover preflight/setup/call/teardown/
final inventory. All close paths retained transaction-state evidence: 85 IDLE,
327 INTRANS and seven INERROR. INERROR reflects deliberately tested SQL failures;
it does not mean seven failed connection establishments. Current read-close
behavior was measured, not changed.

Confirmed: high connection churn is real (the ten-email workflow opened 57
connections; one four-case matched-pair batch opened 159). The successful measured
runs showed bounded local concurrency and no accumulating client connections.
Backend activity sampled during preflight was 15–16, not the provider pooler
client count. No provider limit, per-address failure, or maintenance cause was
confirmed. Smaller sequential batches plus cooldowns were stable in this window;
that is not proof that the earlier intermittent refusal has been fixed. No
retry, TLS downgrade, pooler switch, application pooling, main transaction change
or production configuration change was introduced.

### Independent inventory and ownership

The initial read-only inventory (`pb744fur`) verified TLS and the distinct TEST
identity and found **zero automated test schemas, three preexisting review
schemas**. No matching local state artifacts for those three were found; they
were treated as unidentified/unrelated and never removed or claimed. Each test
run recorded only its own UUID schema and independently confirmed its absence
after teardown, with all preexisting namespaces preserved.

After the browser smoke check, a separate read-only inventory (`wb_ssbo6`)
authenticated again and confirmed **zero automated schemas** and exactly the same
three review schema names as the initial inventory. This establishes current
automated-test cleanup; it does not authorize cleanup of the three review schemas.
No production connection, production inventory, migration, record copy or hash
snapshot was performed. Historical preservation was tested with synthetic records.

### Browser environment readiness and remaining manual work

The TEST-only launcher was started using the runbook command. It successfully
created its own schema, seeded the local 27-scenario review corpus and two fresh
synthetic accounts, and served `/login` with HTTP 200. It was stopped with Ctrl-C;
its private cleanup.txt confirmed own-schema removal, and final independent
inventory preserved exactly the original namespaces. The smoke-check credentials
file was mode 0600. The server is **not left running**; its old accounts/schema
were removed, so do not reuse the smoke-check password.

To begin the actual manual review from your terminal:

```bash
cd /path/to/PhishSense
.venv/bin/python scripts/serve_milestone7_review.py --port 5009
```

Open `http://127.0.0.1:5009/login`. The launcher prints a private accounts.txt path
with a newly generated password for `m7_adaptive@example.invalid` and
`m7_control@example.invalid`. Use separate browser profiles and the full checklist
above. Do not display credentials in the recording. Start fresh each invocation;
no original accounts or participant history are reused. Stop with Ctrl-C and
confirm that run's cleanup.txt before closing the terminal. If connection or
cleanup fails, stop and preserve state.json rather than deleting arbitrary schemas.

Manual completion must still verify all eight achievement presentations,
points/financial feedback, replay/resume persistence, cumulative progress,
new-session budget reset, results/dashboard consistency, learner isolation,
both research conditions, keyboard/screen-reader behavior and narrow-screen layout.
The smoke check is not a substitute for those interactions. No production reward
activation or version 0.7.0 release is authorized by this verification.

Modified in this corrective-action task: test_diagnostics.py,
scripts/validate_milestone6.py, tests/test_database.py,
tests/test_connection_diagnostics.py, MILESTONE7.md and TESTING.md. Existing app,
gamification, scenario, schema, memory profiling/evidence and dashboard optimization
work was preserved. No existing test assertions were weakened; AST comparison
confirmed every pre-existing test_database.py test function is unchanged.
VERSION remains 0.6.0; no staging, commit, push, tag or deployment occurred.


## Final release record — v0.7.0

The user reports that manual browser verification of tested Milestone 7
gamification functionality completed successfully. This is user-reported manual
acceptance, not evidence that every checkbox above was performed. No unchecked
item has been marked complete. Specific cumulative-boundary, accessibility,
layout, replay and cross-condition browser checks remain unconfirmed unless
separately documented; automated evidence for those covered cases is retained.

The actual review launcher on port 5009 was identified and gracefully interrupted.
Its private cleanup marker confirmed removal of its own schema. Independent
TEST-only inventory (private run suffix ybrvd2wf) confirmed zero automated test
schemas and the original three unrelated review schemas preserved. The server
is stopped. Its credentials, private state and diagnostic records are excluded
from Git. No participant or production records were accessed or modified.

Release evidence remains 211 distinct automated passes (145 offline / 66 DB)
across recorded runs; 419 measured successful connections across nine controlled
runs, unresolved earlier refusal cause, and the corrected TEST infrastructure are
preserved above. Final release checks rerun offline tests without opening any
native DB connection, plus syntax, whitespace, file-scope, secret and version
checks. Historical profiling results stay labeled v0.6.0; the optimization,
profiling scripts, report and reviewed figures are included in v0.7.0 without
claiming new profiling measurements.

Production activation remains a separate prerequisite requiring explicit user
authorization: review backup/rollback and backend roles/policies, apply only the
additive 006 migration once to the approved target, then verify before enabling
participant use. Do not run schema.sql on existing production tables. No production
migration, corpus replacement, deployment or Milestone 8 implementation is part
of the Git release. Static attachments remain unchanged.


Final v0.7.0 packaging checks: offline regression 145 passed, 66 DB cases
explicitly deselected, 0.35 s; no new DB regression run or profiling run. All
release Python files compile, selected text passes whitespace/credential checks,
and the five reviewed PNGs pass structure/CRC checks. Source VERSION/current
README/release notes identify 0.7.0; historical release and measured profiling
versions are intentionally preserved. The release excludes .env.example's local
changes, duplicate performance_evidence copies, real environment files, private
accounts, raw database/profiling artifacts and private diagnostic records.
