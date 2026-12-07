# Milestone 8 — Research Participant Management and Group Assignment

Status: v0.8.0 release preparation following automated verification and user-
confirmed successful manual acceptance and screencast completion. Based on
T36–T40 in Alexander_HighLevelDesignDocument_Draft3.docx. Researcher-controlled
CLI enrollment with explicit assignment was approved; no random group assignment
or Milestone 9 implementation is introduced. Production migrations/enrollment
remain separately authorized work. Intermediate pending/version statements below
are historical checkpoints superseded by the final release record.

## Implementation

- T36: generated `P-` plus 12 uppercase hexadecimal characters; no personal input,
  group or performance encoded. A database unique constraint is authoritative;
  a collision aborts atomically without automatic retry. These are pseudonyms,
  not anonymization or passwords. New users receive pseudonymous login emails
  under participants.example.invalid and randomly generated passwords.
- T37: researcher CLI explicitly selects experimental or control; capacity is 15
  for each group. The enrollment service serializes allocation, and database
  unique group/slot constraints enforce 30 total places. It creates new accounts
  only; no existing-user reassignment, automatic enrollment or history backfill.
- T38: no learner-facing enrollment/group-change route. CLI access requires the
  trusted research operator's local credentials and owner-only state files.
  Database FKs and immutability checks preserve enrolled identity/group. This is
  an operator CLI trust boundary, not a new web researcher-role system. Anonymous
  access has no RLS policy; backend role/grants require deployment review.
- T39: sessions snapshot participant_id/user_id/group under a composite FK.
  Responses, confidence, reasoning, timings and performance link through the
  existing session relationship. Existing records retain NULL participant_id;
  no inferred identity or treatment is added. Approved algorithms remain intact.
- T40: offline identity/validation tests and synthetic PostgreSQL enrollment,
  capacity, immutability, historical preservation and group-workflow tests.
  Full pre-existing DB regression passed; structured manual CLI/browser acceptance
  remains pending.

## Migration and historical boundary

007_research_participants.sql adds research_participants, users identity uniqueness,
a nullable session participant reference, immutable enrollment and session identity
checks, and RLS on the new table. Fresh schema.sql includes it. It does not rewrite
existing rows. The application tolerates absence of this migration: existing
non-enrolled training continues. No production migration has been run; applying
006 or 007 in production requires separate explicit authorization and role,
backup/rollback and deployment review. Never run the fresh schema over existing
tables. Existing research-group/history assignments are not imported or changed.

Enrollment is intentionally immutable through this interface. Withdrawal,
reassignment, replacement and retention procedures require separate protocol
review; do not delete/rewrite research records to free a slot. Existing unassigned
public registration remains non-research and cannot consume an enrolled slot by
submitting group or participant fields. No reporting system is implemented here.

## Disposable researcher CLI

All commands currently require TEST_DATABASE_URL identifying a Supabase project
distinct from DATABASE_URL. Native connections are guarded to the exact TEST
routing; verify-full TLS stays enabled. Production mode is not provided. Local
scenario files seed a new owned review schema; no production corpus is read.

```bash
.venv/bin/python scripts/manage_participants.py prepare
# Set this to the private state.json path printed by prepare:
STATE_FILE=/path/to/private/state.json
.venv/bin/python scripts/manage_participants.py enroll --state "$STATE_FILE" --group experimental
.venv/bin/python scripts/manage_participants.py enroll --state "$STATE_FILE" --group control
.venv/bin/python scripts/manage_participants.py serve --state "$STATE_FILE" --port 5010
```

Open http://127.0.0.1:5010/login. Each enrollment prints a private credentials-file
path, never the password. Use separate browser profiles. There is no shared or
published reusable password. State is mode 0600 in a private generated directory;
a random schema ownership marker must match before enrollment, serving or cleanup.
The identifier may be visible; group/slot is not encoded in it. Do not include
private files or password screens in Git or recordings.

Ctrl-C stops the review server but deliberately retains this owned synthetic
corpus until the researcher explicitly cleans up:

```bash
.venv/bin/python scripts/manage_participants.py cleanup --state "$STATE_FILE"
```

Confirm cleanup.txt in the same private folder. It removes only the state-owned
schema with matching TEST identity and ownership marker, never namespaces selected
merely by prefix. No retry occurs after failure. Preserve the private state and
credentials files if commit/cleanup is uncertain; inspect rather than rerunning
or resetting accounts. These files remain outside Git. This launcher is for
synthetic validation, not participant research deployment.

## Initial verification record

- Offline regression: 149 passed, 70 DB cases deliberately deselected, 0.36 s.
- First new participant batch: 8 passed (four offline/four DB), 21.63 s;
  31 successful connections, high-water two, zero active at exit, cleanup confirmed.
- Strengthened ten-response enrolled workflows: both passed, 34.85 s;
  100 successful connections, high-water two, zero active at exit; cleanup confirmed.
- Independent preflight found zero automated schemas and preserved three unrelated
  review schemas. No production connection or real participant data was used.
- Historical v0.7.0 evidence of 211 passes is not a full regression claim for this
  modified build. The current collected suite has 219 cases; broad DB regression
  on the new schema and structured manual acceptance remain to be scheduled.


### CLI smoke validation

prepare, explicit experimental enrollment, explicit control enrollment, serve and
cleanup all completed successfully in one new owned TEST review schema. The
loopback login page returned HTTP 200. The server was stopped gracefully and
explicit cleanup committed after the ownership marker was verified. Passwords
were written only to mode-0600 files in the private state directory and were not
printed. No smoke-check server is left running. These removed smoke accounts
must not be reused; start a new prepare operation for manual review.

This is an initial implementation checkpoint, not a release or full study-readiness
claim. Remaining work: controlled regression of the 66 pre-existing DB cases on
the new schema, concurrency/hostile CLI-state negative testing, and structured
researcher CLI/browser acceptance. Production enrollment and migration remain
blocked until separately authorized. Existing .env.example and duplicate memory
evidence local changes are preserved. No Milestone 9–11 features were started.

## Comprehensive validation — December 6, 2026 (method and initial checkpoint)

New tests cover simultaneous enrollment into the last available slot in both
conditions, duplicate account/identifier rejection, rollback after account insert
and simulated credential-file failure, two completed sessions per participant,
hostile form/session metadata, real second-learner isolation, immutable historical
results, and CLI state/credential handling. Existing assertions are retained.

The diagnostic recorder now protects counters, event writes and atomic manifest
replacement with a reentrant lock. Native connection establishment is outside
that lock: it does not serialize the enrollment race. An offline barrier test
verifies overlapping native calls and intact closure accounting.

CLI state is validated before connecting: owner-only directory/file, no symlink
following, regular file, 8 KiB size bound, exact review schema format, correct TEST
identity, and a 64-character ownership nonce. Database ownership-marker validation
still precedes serving, enrollment and cleanup. Credential files remain exclusive,
mode 0600, and cannot overwrite existing files or follow a symlink. No passwords
are printed or stored in diagnostics. These are narrowly scoped CLI/security and
TEST-instrumentation corrections; training thresholds/scoring remain unchanged.

Initial comprehensive-run evidence: 157 offline passes, 76 DB cases deselected,
0.39 s. The first four new DB cases passed in 16.98 s with 25 successful native
connections, high-water three (owner plus two genuine concurrent workers), active
zero at exit and confirmed cleanup. Both concurrent races admitted exactly one
of two requests at occupancy 14, leaving precisely 15 participants/accounts.
The remaining 72 DB cases are being run in explicit batches of at most four,
with 60-second cooldowns, exact-target guards and failure-stop behavior. The
private batch plan records source hashes, node IDs and per-run output. No single
full-suite pass or stable infrastructure root cause is claimed while runs remain
in progress. No native connection refusals have been observed in completed cases.

### Integrity boundaries and remaining limitations

- Database constraints prevent a second enrollment row for the same user, duplicate
  participant username, slot reuse or capacity overflow. The new-account-only CLI
  cannot relabel an existing account. It does not identify human beings: issuing
  two new identifiers to the same person cannot be detected without a separate
  approved recruitment registry. The researcher must issue one account per
  recruited participant. No PII collection or identity-deduplication protocol was
  silently introduced.
- Pseudonyms are not anonymization. Authorized operators may retain an external
  consent/recruitment mapping under their approved process; this application does
  not create/export such a mapping. Synthetic TEST data is never research data.
- The CLI trust boundary is an authorized local OS operator with database access;
  it is not a new application researcher role. A database owner can change DDL,
  so triggers do not defend against a malicious DBA. Participant web requests
  never obtain CLI/database credentials. Deployment grants require separate review.
- Credential file creation occurs before transaction commit. Failures propagate
  and roll back uncommitted inserts. A network loss during COMMIT can leave its
  outcome uncertain; preserve the owner-only file and verify state without retry
  or resetting the account. CLI success is printed only after commit completes.
- Enrollment immutability intentionally omits withdrawal/reassignment/replacement.
  Changes to those policies require protocol review; no historical data is edited.
- Provider PostgreSQL logging policies are outside the client guarantee: the
  client logs no SQL/bind values. Do not enable unrestricted statement logging
  that could expose hashes or identifiers. Passwords are hashed before SQL.

## Structured manual browser acceptance checklist (issued before user sign-off)

Use only a fresh owned TEST review namespace. The user has now reported successful manual acceptance and screencast completion.
No itemized observation log was supplied; boxes remain unannotated rather than
inventing individual observations. See the final release record below.

- [ ] Prepare succeeds; private state lives outside Git with owner-only permissions.
- [ ] Explicit enrollment produces two different opaque P- identifiers, one per
  selected group; neither identifier encodes group or a person's name/email.
- [ ] Retrieve credentials privately; no password appears in terminal output,
  screenshots, application logs or shared documentation.
- [ ] Both participants log in using the generated email/password in separate
  browser profiles. Dashboard shows only the signed-in participant's pseudonym.
- [ ] First five intermediate emails occur in order for both groups. Classification,
  required reasoning, confidence and immediate feedback still work.
- [ ] Experimental good performance yields the approved post-baseline progression;
  a separate poor-performance session follows the approved decrease rule.
- [ ] Control retains I,I,I,I,I,E,H,I,E,H despite performance; quota/future answers
  remain hidden. Both finish ten distinct emails with matched-pair exclusion.
- [ ] Each perfect session earns 1,250 points and retains $100,000 fictional funds;
  deliberate mistakes use the unchanged penalties. Badges/results agree.
- [ ] Logout/login and resume preserve assignment, identity, answers and budget.
- [ ] Complete a second session: same participant/group, new session budget,
  cumulative rewards, intact earlier history/results and performance calculations.
- [ ] A copied other participant results URL is rejected. Foreign item references,
  forged group/participant fields and tampered cookies do not grant access/change
  assignment. No web enrollment/reassignment route is available.
- [ ] Wrong/missing credentials fail without private detail. Existing ordinary
  registration stays unassigned and does not consume a research place.
- [ ] Keyboard/focus, narrow-screen layout, progress and feedback remain usable.
  Static attachments remain inert; no attachment feature is introduced here.
- [ ] Stop server with Ctrl-C; explicitly clean up using the same state file and
  confirm cleanup.txt. If anything fails, preserve state and stop—never delete
  unknown namespaces or reuse a password after its TEST schema was removed.

## Exact local review commands

Run from the project directory; keep local .env values private. Do not export TEST
as the normal DATABASE_URL: the CLI performs separation checks before internal
routing. It has no production mode and does not apply migrations to existing data.

```bash
cd /Users/jamielynn415/PhishSense
.venv/bin/python scripts/manage_participants.py prepare
```

Copy the printed state.json path into this variable (it is a local file path,
not a connection string). Then explicitly enroll one synthetic account per group:

```bash
PHISHSENSE_M8_STATE='/replace/with/the/printed/state.json'
.venv/bin/python scripts/manage_participants.py enroll --state "$PHISHSENSE_M8_STATE" --group experimental
.venv/bin/python scripts/manage_participants.py enroll --state "$PHISHSENSE_M8_STATE" --group control
```

The CLI prints each private credential-file path after successful commit. On
macOS, open both locally in TextEdit without printing passwords to the terminal:

```bash
open -a TextEdit "$(dirname "$PHISHSENSE_M8_STATE")"/P-*.txt
.venv/bin/python scripts/manage_participants.py serve --state "$PHISHSENSE_M8_STATE" --port 5010
```

Use http://127.0.0.1:5010/login in separate browser profiles. Learner pages are
/dashboard, /inbox, /results, /history and /mistakes. Close/hide the credential
windows before recording. Never commit/share the private directory or .env.
Stop serving with Ctrl-C in that terminal, then explicitly remove only its owned
synthetic schema:

```bash
.venv/bin/python scripts/manage_participants.py cleanup --state "$PHISHSENSE_M8_STATE"
open -a TextEdit "$(dirname "$PHISHSENSE_M8_STATE")/cleanup.txt"
```

A successful cleanup invalidates those synthetic accounts. A new prepare run
creates a fresh namespace and fresh credentials. Never point the normal
production-connected Flask process at these test accounts.


## Final comprehensive verification — December 6, 2026

**237 distinct passing tests: 160 offline and 77 database-dependent, zero failures,
zero skips and zero remaining unexecuted database cases.** This is the union of
explicit recorded runs, not a claim of one monolithic pytest invocation. Exact
node-ID coverage was compared against final collection: all 77 DB nodes occur
once in the controlled execution plan/evidence. All original assertions remain
intact. The final offline run passed 160 with native DB calls forbidden; 77 DB
cases were intentionally deselected there, not counted as skipped or passing.

The first new batch ran four concurrency/duplicate/rollback cases. The private
sequential plan then ran 72 cases in 19 batches of two to four, with 60-second
cooldowns. A final standalone test applied the additive migration to a populated
synthetic v0.7.0 schema. Every guarded run checked distinct TEST identity, verified
TLS, exact native connection routing, owned schema manifests and cleanup. Tests
never accessed production, public participant tables or existing review data.

### Requirements and observed evidence

| Requirement | Verified outcome |
|---|---|
| Unique pseudonyms without PII/group encoding | Strict opaque format, CSPRNG generation, DB uniqueness and collision rollback pass; usernames take no personal/group inputs. |
| Duplicate enrollment | Repeated user/identifier rows and cross-group identifier collision are rejected; no second account remains. This does not identify duplicate human recruitment; external researcher issuance controls remain required. |
| 15 per group, concurrent overflow | Both group races start at 14 with two real workers: one succeeds, one is rejected; exactly 15 users/enrollments and unique slots remain. Both sequential full-group rejections also pass. |
| Immutable assigned condition | Hostile form/signed-cookie metadata cannot change the authoritative DB group; immutable enrollment trigger and user identity FK reject direct reassignment. Untrusted/tampered auth cookies and protected routes retain prior security coverage. |
| Learner isolation | A real second participant cannot retrieve foreign results or training items. Existing forged-session read/write rejection passes; foreign reward summary returns None, own rewards remain zero, and own history/mistakes ignore hostile user query hints. |
| Rollback/no orphan records | Injected failure after user INSERT and before credential-file/transaction completion leaves zero users and zero enrollments. Duplicate failures preserve the original account only. Unknown COMMIT outcomes remain a network limitation, not assumed rollback. |
| Multiple-session integrity | Both groups complete two sessions with consistent participant/group linkage; previous sessions/responses compare exactly, and cumulative points reach 2,500 for two perfect sessions. |
| Historical/non-research preservation | Legacy protocol resume, historical completed results, ordinary unassigned accounts, and absent reward migration behavior all pass. The actual 007 migration over populated v0.7.0 DDL preserves every original field in eight tables, including hashes, responses/reasoning/timing/confidence, metrics and reward ledgers; new participant refs are NULL and no enrollment is inferred. |
| Adaptive/control research behavior | All three experimental outcomes, fixed control sequence, balanced 5/5 selection with approved 2/3 baseline, pair exclusion, ordering, fallback, metrics and reward rules pass unchanged. Dashboard bounded-stream memory tests also pass. |
| Credential/CLI security | Owner-only bounded state, correct project/schema/nonce, no symlink following, ownership-marker checks, exclusive mode-0600 credentials, no overwrite and no password stdout pass. FIFO/directory/malformed-JSON states reject without blocking or descriptor leaks. Actual HTTP authentication for both fresh CLI accounts passed privately. |

No duplicate-person detector, new researcher web role, public enrollment API,
assessments, exports or new research protocol was introduced. Backend-DBA trust,
external recruitment deduplication and deployment-role reviews remain limitations,
not silently claimed solved. Future research analyses must join the actual
enrollment/session participant_id; a legacy study_group label alone is not proof
of researcher enrollment. The new table represents one approved 30-person cohort;
withdrawal, replacement and additional-cohort policies remain outside this CLI.

### Controlled database runs

| Run | Outcome | Native connection attempts | Local high-water | Private diagnostic directory |
|---|---|---|---|---|
| Concurrency / duplicate / rollback | 4 passed | 25 | 3 | phishsense-db-run-c48ns1zm |
| Controlled batch 1 | 2 passed | 212 | 2 | phishsense-db-run-23mapcn5 |
| Controlled batch 2 | 4 passed | 156 | 2 | phishsense-db-run-kn0a1sq5 |
| Controlled batch 3 | 4 passed | 160 | 2 | phishsense-db-run-vixl49pv |
| Controlled batch 4 | 4 passed | 140 | 2 | phishsense-db-run-ovc6y_zg |
| Controlled batch 5 | 4 passed | 37 | 2 | phishsense-db-run-s6dkw99a |
| Controlled batch 6 | 4 passed | 32 | 2 | phishsense-db-run-vv9swsn5 |
| Controlled batch 7 | 4 passed | 134 | 2 | phishsense-db-run-ok5tm0dx |
| Controlled batch 8 | 4 passed | 70 | 2 | phishsense-db-run-uv4u2250 |
| Controlled batch 9 | 4 passed | 15 | 2 | phishsense-db-run-p3ukddr2 |
| Controlled batch 10 | 4 passed | 168 | 2 | phishsense-db-run-dd10ey5y |
| Controlled batch 11 | 4 passed | 74 | 2 | phishsense-db-run-z5evoqyj |
| Controlled batch 12 | 4 passed | 159 | 2 | phishsense-db-run-adsf5e8j |
| Controlled batch 13 | 4 passed | 41 | 2 | phishsense-db-run-axpo7ad9 |
| Controlled batch 14 | 4 passed | 34 | 2 | phishsense-db-run-v59hhis9 |
| Controlled batch 15 | 4 passed | 21 | 2 | phishsense-db-run-irup13e7 |
| Controlled batch 16 | 4 passed | 108 | 2 | phishsense-db-run-aeulohrq |
| Controlled batch 17 | 4 passed | 95 | 2 | phishsense-db-run-6z4flr5r |
| Controlled batch 18 | 4 passed | 21 | 2 | phishsense-db-run-9sqx5vw1 |
| Controlled batch 19 | 2 passed | 100 | 2 | phishsense-db-run-uzlf5ate |
| Populated v0.7.0 migration | 1 passed | 5 | 2 | phishsense-db-run-7hvm8jua |

All rows report zero failed connection attempts, zero active clients on exit,
and confirmed cleanup. Combined measured native establishment/closure counts are
**1807 / 1807**. Median establishment latency is
**0.1034 s** (maximum **0.5369 s**);
median lifetime **0.1370 s** (maximum **37.5605 s**).
Local high-water three occurred only during the actual simultaneous enrollment
races; other DB runs peaked at two. Backend activity snapshots were 15–17 and do
not establish the provider's pooler client count or admission limit. These are
instrumented test measurements, not new application memory-performance results.

The private plan/result record is in the OS temporary directory named
`phishsense-m8-verification-d1k8ngts`; per-run directories above contain owner-only
manifest.json and connections.jsonl. Raw diagnostics and credentials remain
outside the repository. Source hashes/node lists and UTC timestamps are retained.
A final CLI state-file hardening iteration added nonblocking file open and
explicit descriptor ownership; it was verified by three extra offline cases and
the subsequent live CLI smoke check, without changing DB enrollment logic. The
participant module's stale pure-only header was corrected with executable AST
verified identical. No metadata difference is represented as an unchanged source
snapshot or a new full-suite invocation.

No connection refusal occurred in this verification window. The earlier
Milestone 6/7 intermittent refusal root cause remains unresolved. Bounded local
counts and successful controlled runs do not prove provider infrastructure is
fixed. If refusal recurs, stop immediately, retain private diagnostics/ownership
state, do not auto-retry or downgrade TLS, and correlate sanitized UTC failure
windows with TEST pooler/Postgres logs before resuming.

### Final cleanup and real HTTP smoke check

All **77 generated pytest schemas** are independently confirmed absent in the
recorded final inventories. The freshly prepared CLI schema was populated with
one experimental and one control synthetic account. Separate HTTP cookie jars
completed real login → dashboard → inbox checks for both using private generated
credentials, without displaying their passwords. The smoke server used loopback
port 5011 to avoid interfering with any user's server; manual instructions above
use 5010 (choose another free port if needed). It was stopped gracefully and its
owned schema removed by explicit CLI cleanup after ownership-marker validation.

A separate final read-only TEST inventory (`phishsense-db-run-0e7bckuv`) confirmed
zero automated schemas and exactly the same three unrelated review schema names
as the initial inventory (`phishsense-db-run-i36zvn2s`). No unidentified schema was
removed or claimed as owned. The latest smoke-check accounts no longer exist;
use prepare/enroll commands above for new manual-review accounts. No review
server was deliberately left running by this validation task.

### Readiness and boundaries

Automated verification is complete for the collected scope. The structured
manual checklist above remains **unperformed/unconfirmed**; automated WSGI/HTTP
checks are not marked as human browser/accessibility observations. The CLI remains
TEST-only, not ready for live participant recruitment or production activation
without separate explicit authorization, migration/grant/retention review and
researcher manual acceptance. No production data, schema, configuration or
participant history was accessed or modified.

Application VERSION remains **0.7.0**. No stage, commit, push, tag, release or
deployment occurred. Existing dashboard optimization, profiling report/figures
and the unrelated .env.example/performance_evidence local changes were preserved.


## Final v0.8.0 manual acceptance and release record

The user confirmed successful completion of Milestone 8 manual acceptance testing
and its screencast, and authorized release preparation. This is recorded as
user-reported acceptance of the participant enrollment/login, assigned-condition
training, identity/data linkage and isolation workflow. No individual screenshot
log or per-checkbox results were supplied. Detailed accessibility, capacity-edge
or other observations are not fabricated; automated evidence remains separately
identified above. The issued checklist is preserved as the acceptance procedure.

The actual manual-review process on port 5010 was verified to be this CLI's serve
process using its known state, then gracefully interrupted. The CLI verified that
state's ownership marker and committed removal of only its TEST review schema.
A separate read-only guarded inventory (private suffix tmrqoeor) confirmed zero
automated schemas and three unrelated review schemas preserved. Credentials and
state remain private outside Git; the removed review accounts cannot be reused.
No production data, connection, migration or schema was accessed/modified.

The release preserves **237 distinct passing automated cases across controlled
runs (160 offline / 77 database-dependent), zero failures/skips**, and the exact
per-run evidence above. It is not a claim of one comprehensive invocation. The
1,807 successful measured connections/closures and the unresolved earlier
intermittent refusal root cause remain documented. No new DB regression or
memory profiling run is required solely for version/documentation changes.

Production migrations **006 and 007 remain unapplied and require separate explicit
authorization**, including backup/rollback, deployment roles/RLS and retention/
reassignment review. CLI production mode is not provided; source publication is
not participant recruitment or deployment. Existing non-research/history rows
are not enrolled/backfilled. The operator trust boundary and duplicate-human
recruitment limitation remain as documented above. No Milestone 9 is implemented.

Application VERSION/current release references are **0.8.0**. Historical v0.7.0
migration fixtures, prior release notes and v0.6.0 memory evidence retain their
original versions. Release scope excludes environment files/local .env.example
changes, private manifests/diagnostics/accounts, participant records, raw test
artifacts and duplicate performance_evidence copies. Existing memory optimization,
profiling sources/report and reviewed figures remain preserved from v0.7.0.


Final v0.8.0 packaging checks: 160 offline cases passed in 0.37 s with native
connections forbidden and 77 DB cases deliberately deselected (not skipped).
The recorded 237-case evidence is retained; no fresh comprehensive DB run or
performance measurement is claimed for documentation/version changes. Syntax,
whitespace, configured/generated-secret scans, release consistency and exact
15-file scope checks passed. Current source version is 0.8.0; adaptive protocol
versions and the v0.7.0 migration baseline are unchanged. Independent cleanup
inventory matched the prior three unrelated review names exactly. The final
source release does not authorize production 006/007 migrations or deployment.
