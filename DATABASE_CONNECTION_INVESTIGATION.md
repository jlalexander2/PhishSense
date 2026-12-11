# TEST connection-refusal investigation — December 11, 2026

This is a supplemental post-Milestone 9 verification investigation, not a new
milestone. VERSION remains 0.9.0. No production access, connection configuration
change, automatic retry, pooling change or release operation is authorized here.

## Confirmed evidence

- The final two owned schemas from the interrupted correction run are absent in
  an independent guarded inventory. Its seven pre-existing namespaces are still
  present; no unrelated schema was removed. The inventory used verified TLS and
  explicitly verified a different Supabase project from production, without
  connecting to production. Private inventory evidence ends in `4l92oi6q`.
- TEST uses the shared Supabase **session pooler**, port 5432. Psycopg 3.2.13 uses
  libpq 17.0.6. Connections enforce `sslmode=verify-full`, system/trusted CA,
  ten-second connection timeout and disabled automatic prepared statements.
- A separate read-only snapshot found TLS active, READ COMMITTED isolation,
  PostgreSQL max_connections 60, 15 visible backend processes (six idle, one active,
  eight with no reported state), statement timeout two minutes and idle transaction
  timeout zero. This is an instantaneous backend snapshot, not pooler client
  utilization or evidence of capacity at the failure time. The inspecting process
  had a file-descriptor soft limit of 1,048,575; its limit alone says nothing about
  other processes or sockets at the earlier failure.
- Application database routes close acquired connections in `finally`; connection
  initialization closes on setup exception. Fixture setup closes connections if
  schema selection fails. The function-scoped fixture retains its owner for
  cleanup, commits the DROP and closes even on test failure. Native connection
  failures have no acquired connection to close. Recorder context/close paths
  record closure and transaction state without SQL, secrets or connection strings.
- The interrupted 14-batch sequence recorded 738 attempts, 737 successes and 737
  closures; local high-water four (deliberate concurrency plus fixture owner), and
  zero tracked active connections at each process exit. Median lifetime 0.1375 s,
  maximum 23.2652 s. Maximum wall-clock rolling-minute attempts: 161. These are
  instrumented local counts; unrelated clients are not measured.
- Failure at **2026-12-11 04:57:37.783 UTC** occurred during test call, after
  0.044788 s, category `connection refused`, SQLSTATE absent, one existing tracked
  connection active. It was a new-connection establishment failure, not a recorded
  SQL constraint error, deadlock or certificate/authentication failure. Held-owner
  cleanup committed, and independent inventory later confirmed absence.
- The previously blocked fixed-control performance-independence test subsequently
  passed individually: one pass, 117 successful connections, zero failures,
  high-water two, zero active at exit and independently confirmed cleanup.

## Interpretation and limitations

No accumulating instrumented connection leak is evidenced. Per-request connections,
function-scoped schemas and full ten-response workflows produce substantial churn;
that may stress a shared endpoint, but is **not proof** of the refusal's cause.
The short establishment failure is consistent with a listener/network-path refusal.
Provider listener availability, shared pooler admission behavior, DNS address-specific
reachability and local network/security software remain hypotheses. The evidence
cannot attribute the root cause definitively to the app, local machine or provider.
A later successful connection does not prove the intermittent problem is fixed.

The session pooler suits session settings and schema-scoped tests; changing to
transaction pooling would require separate analysis of search_path/session settings.
No such change has been made. PostgreSQL backend limits and pooler client limits
are different; actual pooler capacity must be checked in the TEST dashboard.
See [Supabase connection documentation](https://supabase.com/docs/guides/database/connecting-to-postgres)
and [pooling and limits](https://supabase.com/docs/guides/database/connecting-to-postgres/pooling-and-limits).

## Provider-side evidence to compare

In the **disposable TEST project**, open Logs/Logs Explorer and select PostgreSQL
and Supavisor/pooler logs (availability depends on dashboard permissions/plan).
Compare the UTC failure window above, including a few minutes on either side.
Look for listener restarts, maintenance, admission/client-limit errors, backend
connection-limit messages and pool exhaustion. Check Database connection/pooler
settings and resource graphs for that window. Preserve error categories/timestamps,
not connection strings or raw credential-bearing log exports. Prior negative
constraint tests intentionally exercise uniqueness/check/foreign-key errors; those
SQLSTATE errors do not explain a TCP connection refusal.

## Controlled continuation

Only previously unexecuted cases are run, at most two per process, with ten-second
inter-batch pauses, existing assertions, fail-closed target guards, TLS and private
connection manifests. Stop on first failure; no silent retries or production fallback.
Each successful batch independently inventories cleanup. If establishment fails,
held-owner cleanup may commit but absence remains unverified until a later explicitly
resumed independent inventory. Private evidence is outside the repository under
`/private/tmp/phishsense-session-correction/`; do not publish raw manifests or credentials.

## Continuation results

The blocked control case and all 57 previously unexecuted cases now have passing
evidence. Consolidated suite: **315 distinct passes (231 offline, 84 database)**,
zero remaining blocked/unexecuted cases. Offline validation explicitly prohibited
native database connections; 84 DB cases were deliberately deselected there.
This is evidence across controlled runs, not a claim of a single uninterrupted run.

Two older UI assertions initially failed without any connection failure:
`test_gamification.py` expected unformatted `1250` in HTML despite approved `1,250`
formatting; its display assertion now requires the exact thousands-separated value,
while numeric reward assertions are unchanged. `test_milestone6.py` globally forbade
zero-percent text, inadvertently matching achievement progress; the no-invented-score
assertions now target the performance metrics and additionally require unknown
accuracy/time/confidence placeholders. No product logic changed. Subsequent passes
supersede those failures. A private assertion-location hook initially raised an
AttributeError; it was corrected outside the repository, and both diagnostic runs
confirmed cleanup. None of these was a connection-refusal event.

Across **35 instrumented inventory/test/diagnostic processes in this continuation**:
**1,490 attempts, 1,490 successes, zero failures, 1,490 closures**, local high-water
three and zero active at every process exit. Median establishment 0.0971 s, p95
0.1203 s, maximum 0.4181 s; median lifetime 0.1283 s, maximum 36.0956 s.
All **62 newly owned automated schemas** were independently confirmed absent.
The seven pre-existing namespaces remained intact. This excludes the separate
single read-only configuration snapshot and any later browser/review activity.
The previous 28-schema checkpoint also has confirmed cleanup, including the two
independently verified at the start of this investigation.

Stable continuation is further evidence against persistent tracked leakage, but
neither resolves the historical refusal nor identifies a provider/local root cause.
Compare provider logs before proposing connection architecture changes. No retry,
pooling, timeout, TLS, endpoint or production configuration changes were made.


## Authorized source release checkpoint — v0.9.1

The user has now authorized the supplemental source release. VERSION is 0.9.1;
earlier 0.9.0/pending-release statements are historical preparation checkpoints.
All six approved UI phases, 315 distinct automated passes, 18/18 accepted manual
persistence checks, browser evidence and targeted contrast measurements are
preserved. Human accessibility limitations and the unresolved intermittent refusal
remain documented. The TEST review environment is preserved; no production access,
migration or deployment is part of this source release. See V091_RELEASE_READINESS.md.
