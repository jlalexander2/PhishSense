# PhishSense v0.6.0 — memory performance-testing report

Historical evidence note: this study measured the v0.6.0 baseline and local
optimization. The optimization, harness and reviewed figures are included in
v0.7.0; these are not newly measured v0.7.0 results. See releases/v0.7.0.md.

Status at profiling: dashboard memory optimization implemented locally and measured. Targeted
regression tests passed. See the authorized follow-up section below for before/
after results. Version remains 0.6.0; scenarios, protocols and production records
were not changed. Full Milestone 6 regression/browser sign-off remains pending.

## Purpose and profiler selection

Measure Python backend memory through startup, authentication, dashboard loading,
scenario selection, training, feedback, results, repeated history reads and logout.
The actual profiler is Python's built-in **tracemalloc**, started before imports
with `-X tracemalloc=5`. It records allocation locations, current traced bytes,
peaks and snapshot differences. Process RSS is measured separately using macOS
`ps`; `resource.getrusage` records cumulative process high-water memory.

The environment is macOS/Darwin arm64, Python 3.9.6, Flask 3.1.3, psycopg 3.2.13
and python-dotenv 1.2.1. No optional memory_profiler, Memray, psutil or plotting
package was installed; no dependency/application changes were needed.
`tracemalloc` is an actual allocation profiler, not an estimate from object sizes.
Its tracing excludes some native allocations; RSS provides complementary process
context. Official references: [tracemalloc](https://docs.python.org/3.9/library/tracemalloc.html)
and [resource](https://docs.python.org/3.9/library/resource.html).

## System under measurement and safety

- Application baseline: commit `7069467d2eb82fe24c2e91e4ffedb0eedbf69a32`, v0.6.0.
  The new local profiling harness is instrumentation, not an application feature.
- Harness: `scripts/profile_memory.py`; run without Flask debug/reloader or a
  separate production-connected server. It invokes real Flask routes via the
  in-process WSGI test client and uses real PostgreSQL queries.
- TEST_DATABASE_URL must identify a different Supabase project from DATABASE_URL.
  Production identity is compared locally; production is never connected to.
  Actual psycopg connections are guarded to the exact configured TEST routing.
  TLS hostname/certificate verification remains enabled.
- Each run creates one new generated review schema in TEST. It seeds 27 local
  refined fictional scenarios, preserving labels/IDs/pairs, plus two new synthetic
  users. No existing accounts, participant responses or database history is copied.
  The refined copy is explicitly a review fixture, not production activation.
- Each run completes one experimental and one control session (20 responses),
  asserts five-phishing/five-legitimate balance and completion, and checks the
  recorded post-baseline difficulty. Experimental responses are correct with
  confidence 4; controls intentionally answer incorrectly with confidence 4.
- Five read cycles then GET dashboard, history and results for both users: **30
  repeated read requests**, with record count fixed at 20 responses. A GC checkpoint
  follows every cycle. Both users log out in the final harness version.
- The original schema-owner connection performs cleanup of only that run's schema.
  Cleanup was verified by querying that schema's absence. Existing manual/review
  schemas were not reset. Synthetic credentials are random and never printed or
  included in reports. On failure, stop; do not retry or use production.

## Experimental design and measurement definitions

One pilot and two comparable fresh-process baseline runs were collected. Each
process used a new disposable schema and synthetic users. The pilot revealed
snapshot overhead; the finalized harness added explicit snapshot checkpoints,
per-operation incremental peaks and logout phases. Do not pool the pilot with the
two finalized runs as three identically instrumented trials.

The finalized runs share the profiler script hash recorded in their JSON files;
a copy of the measured harness is retained beside each run for attribution.

- **Current Python MiB:** live allocations traced by Python at a checkpoint.
- **Absolute phase peak:** maximum traced live memory after resetting the peak
  immediately before that operation. It includes allocations already alive.
- **Incremental phase peak:** absolute phase peak minus traced memory at operation
  start. This is not total cumulative bytes allocated or a process RSS peak.
- **RSS MiB:** resident process memory at the checkpoint, including native code,
  test-client/profiler effects, shared/runtime pages and allocator retention. It
  is not Python heap size or exclusive/private application memory.
- **Process high-water:** cumulative OS maximum, not a per-operation maximum.
- **Trace metadata:** additional storage used internally by tracemalloc. Do not
  add it to RSS; RSS already includes profiler memory.
- All memory quantities use **MiB = 1,048,576 bytes**. Python current memory is
  sampled at a nominal 100 ms interval; GIL/scheduling can delay samples. Phase
  peaks also capture Python allocation spikes missed by sampled timeline points.
- Snapshot capture itself is measured as instrumentation, not an application
  operation. Snapshot loading/comparison and report generation occur after the
  recorded workload and are not included in its final checkpoint.

An additional isolated computation benchmark supplies 1, 10 and 100 synthetic
completed sessions (10/100/1,000 responses) to the existing session/history
functions. Fixture construction precedes each operation peak reset; input data
remains live while measuring. This is a component benchmark, not a database or
browser history load test. Inputs contain synthetic 400-character reasoning.

## Collected evidence

Local artifacts, outside Git:

| Run | Role | Duration through final checkpoint | Lifecycle | Own-schema cleanup |
|---|---|---:|---|---|
| `/private/tmp/phishsense-memory-baseline-01` | Pilot | 56.379 s | Both groups, 20 responses, five read cycles; before added logout/checkpoints | Verified |
| `/private/tmp/phishsense-memory-baseline-02` | Baseline A | 55.671 s | Both groups, 20 responses, five read cycles and logout | Verified |
| `/private/tmp/phishsense-memory-baseline-03` | Baseline B | 57.049 s | Both groups, 20 responses, five read cycles and logout | Verified |

Each directory contains measurements.json, phases.csv, timeline.csv, allocation
snapshots, and three self-contained HTML profiler-evidence views. The JSON records
completion, source commit, profiler parameters, corpus, response count and cleanup.
No connection failure occurred in these three runs. This does not resolve the
previous intermittent Supabase issue or complete the 32 outstanding regressions.

### Representative application measurements

Current/absolute-peak Python values are almost identical across finalized runs.
RSS differs appreciably; it includes instrumentation and operating-system effects.

| Checkpoint | Current Python A/B (MiB) | Incremental peak A/B (MiB) | RSS A/B (MiB) |
|---|---:|---:|---:|
| Application imports/configuration | 21.449 / 21.448 | 15.902 / 15.901 | 67.73 / 68.84 |
| Experimental registration | 23.335 / 23.335 | 0.474 / 0.474 | 105.53 / 107.61 |
| Experimental authentication | 23.393 / 23.393 | 0.330 / 0.330 | 105.98 / 107.88 |
| Empty learner dashboard | 23.438 / 23.438 | 0.438 / 0.438 | 106.45 / 108.30 |
| Experimental scenario selection | 23.512 / 23.513 | 0.641 / 0.642 | 107.03 / 108.91 |
| Response five, including adaptive decision/feedback | 23.718 / 23.717 | 0.350 / 0.348 | 112.97 / 115.05 |
| Experimental session results | 23.734 / 23.735 | 0.735 / 0.735 | 114.31 / 116.64 |
| Control session results, after shared template warm-up | 23.845 / 23.851 | 0.078 / 0.078 | 76.66 / 117.41 |
| Final checkpoint after logout/cleanup/GC | 23.624 / 23.627 | Not an operation | 114.16 / 128.77 |

The first results render reached an absolute Python phase peak of approximately
24.455 MiB. The second group's smaller results peak is consistent with shared
framework/template warm-up; it is not evidence that the control algorithm is
inherently more memory-efficient. Group order was fixed, not randomized.

### Fixed-data retention check

| Checkpoint | Baseline A current Python | Baseline B current Python |
|---|---:|---:|
| After repeated-read cycle 1 and GC | 23.7361 MiB | 23.7394 MiB |
| After repeated-read cycle 5 and GC | 23.7572 MiB | 23.7611 MiB |
| Difference, cycle 1 → 5 | **21.61 KiB** | **22.22 KiB** |

No new training records were added during these reads. Final-minus-warm snapshot
attribution includes sampling/phase bookkeeping in the harness, about 12 KiB in
Jinja environment allocations, and small rendered-template/runtime allocations.
History and logout templates were first visited after the warm snapshot, so this
comparison also includes legitimate late template warm-up. Allocation differences
are not all application-retained objects. Final Python current memory after
cleanup is below the post-session warm checkpoint in both runs.

**Finding:** no substantial unbounded growth or confirmed memory leak was observed
in this short, fixed-data workload. The roughly 22 KiB difference is real but is
not sufficient evidence of an application leak. A longer soak/concurrency test
would be required to assess other workloads.

### Profiler overhead and history scaling

Warm snapshot capture added an incremental traced peak of approximately **12.071
MiB** in each finalized run, reaching about **35.785 MiB** absolute traced memory.
This was the profiler's work, not the training workflow. In run A, RSS rose from
81.22 to 114.27 MiB around that capture; OS high-water also includes transient
snapshot effects. Treating that increase as a dashboard leak would be incorrect.

The controlled analytics benchmark (run A; run B closely matched):

| Synthetic history | Input responses | Incremental computation peak | Current traced memory after operation |
|---|---:|---:|---:|
| 1 completed session | 10 | 0.0427 MiB | 21.3229 MiB |
| 10 completed sessions | 100 | 0.1508 MiB | 21.5510 MiB |
| 100 completed sessions | 1,000 | 1.4314 MiB | 23.8252 MiB |

After releasing inputs/results and collecting garbage, Python current memory
returned to approximately **21.29 MiB**. Increasing input and result structures
explains this growth; it is not persistent growth at fixed input size. Code review
confirms learner_history fetches all learner responses and constructs multiple
lists/dictionaries for summaries. The benchmark demonstrates a scaling opportunity,
not a confirmed performance defect for the intended small capstone workload.

## Initial baseline decision (historical; follow-up implemented below)

**No application optimization was implemented during the initial baseline.** The user required a proposal
before optimization, and the baseline did not establish a leak. The implemented
work is measurement tooling, isolation, reporting and profiler-overhead controls;
these are not claimed as application memory improvements or before/after gains.

Potential targeted improvement, only after approval: let the dashboard retrieve
completed-session aggregate statistics without loading every historical reasoning
string and response dictionary. Keep detailed responses for the results/history
views, potentially with approved pagination. Preserve response-weighted accuracy,
completion definitions, confidence/time calculations, legacy handling, ownership
filters and research protocols. This would require equivalence/security tests and
fresh baseline/optimized measurements under identical inputs.

Expected direction is lower dashboard memory as history grows; no percentage
saving is asserted. Existing explicit response closure/connection cleanup and
inert rendering were retained. Do not change authentication hashing, quotas or
adaptive thresholds as a memory shortcut.

At that initial checkpoint, the assignment's implemented-improvement portion was
pending approval. The subsequent authorized implementation and measured benefit
are documented below; no leak fix or unmeasured benefit is claimed.

## Exact reproducible commands

From the project root, with the existing local .env containing DATABASE_URL and a
separate disposable TEST_DATABASE_URL (never paste credentials into commands):

```bash
PROFILE_ROOT="$(mktemp -d /private/tmp/phishsense-memory.XXXXXX)"
for trial in 01 02 03; do
  .venv/bin/python -X tracemalloc=5 scripts/profile_memory.py \
    --output "$PROFILE_ROOT/trial-$trial" --read-repeats 5 || break
done
printf '%s\n' "$PROFILE_ROOT"
```

No dependency installation or normal Flask server is needed. All three future
runs use the same finalized harness. A run fails if its output directory already
exists; choose a fresh root. **Stop on failed status or cleanup failure.** Retain
partial artifacts, do not blindly retry or drop other schemas. Longer read-only
soak profiling can use `--read-repeats 30` in a separate fresh run after reviewing
baseline results; it is not a concurrent-user benchmark.

Inspect aggregate evidence and native profiler snapshots without connecting to a DB:

```bash
cat "$PROFILE_ROOT/trial-01/phases.csv"
open "$PROFILE_ROOT/trial-01/overview.html"
open "$PROFILE_ROOT/trial-01/phases.html"
open "$PROFILE_ROOT/trial-01/allocations.html"
```

tracemalloc has no dedicated GUI viewer. Use the following actual snapshot
comparison for raw profiler evidence:

```bash
.venv/bin/python - "$PROFILE_ROOT/trial-01" <<'PY'
import sys, tracemalloc
from pathlib import Path
p = Path(sys.argv[1])
a = tracemalloc.Snapshot.load(str(p / 'warm.snapshot'))
b = tracemalloc.Snapshot.load(str(p / 'final.snapshot'))
for stat in b.compare_to(a, 'lineno')[:15]:
    print(stat)
PY
```

Snapshots expose allocation file locations, not object values. Keep all raw
artifacts local/private; do not commit generated profiles or synthetic credentials.

## Meaningful screenshots for the assignment

Use these three distinct views from the same completed run:

1. **Lifecycle timeline:** overview.html, showing startup/warm-up and fixed-data
   reads. Caption the profiler, v0.6.0, synthetic workload and Python-MiB axis.
2. **Operation measurements:** phases.html, showing startup/authentication,
   dashboard/selection, response-five/results and repeated-read checkpoints.
   Capture upper/lower portions as separate screenshots if needed. Explain phase
   peak versus RSS and identify snapshot-instrumentation rows explicitly.
3. **Allocation attribution:** allocations.html, showing actual snapshot
   differences by file/line. Explain profiler bookkeeping, late template caching
   and why retained bytes alone do not establish a leak.

These HTML pages visualize actual tracemalloc evidence; they are not screenshots
of a third-party profiler GUI. Preserve the JSON/CSV/snapshot files so the evidence
can be checked. For an additional raw-profiler screenshot, run the snapshot command
above in a clean terminal and capture its allocation-difference output.

On macOS, open the page, hide unrelated tabs/credentials and use Command-Shift-4
(or Command-Shift-5). Include readable headers/units and relevant rows; avoid an
entire oversized table reduced to unreadable text. Do not capture .env, account
password files or database dashboards. Actual captured images are listed below.

Optional reproducible Chrome screenshots (change EVIDENCE to the completed run):

```bash
EVIDENCE=/private/tmp/phishsense-memory-baseline-03
CHROME='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
BROWSER_PROFILE="$(mktemp -d /private/tmp/phishsense-profile-browser.XXXXXX)"
"$CHROME" --headless --disable-gpu --no-first-run --disable-background-networking \
  --user-data-dir="$BROWSER_PROFILE" --window-size=1440,1100 \
  --screenshot="$EVIDENCE/overview.png" "file://$EVIDENCE/overview.html"
"$CHROME" --headless --disable-gpu --no-first-run --disable-background-networking \
  --user-data-dir="$BROWSER_PROFILE" --window-size=2200,2800 \
  --screenshot="$EVIDENCE/phases.png" "file://$EVIDENCE/phases.html"
"$CHROME" --headless --disable-gpu --no-first-run --disable-background-networking \
  --user-data-dir="$BROWSER_PROFILE" --window-size=1440,1400 \
  --screenshot="$EVIDENCE/allocations.png" "file://$EVIDENCE/allocations.html"
```

## Captured profiler-evidence screenshots

The following genuine screenshots were captured from completed baseline B and
visually checked. They display measurements from tracemalloc, not illustrative
numbers or a fabricated profiler interface:

- `/private/tmp/phishsense-memory-baseline-03/overview.png` — 1440×1100, lifecycle timeline.
- `/private/tmp/phishsense-memory-baseline-03/phases.png` — 2200×2800, full lifecycle table; zoom or crop relevant rows for slides.
- `/private/tmp/phishsense-memory-baseline-03/allocations.png` — 1440×1400, final-minus-warm allocation attribution.

Use the HTML/CSV/snapshots beside these images as original evidence. The sampled
timeline can miss brief peaks; the phase table includes the approximately 35.79
MiB profiler-snapshot peak even when the sampled line does not show that spike.
Screenshots alone are not proof of a leak or of an implemented optimization.

## Limitations and interpretation boundaries

- Backend process only: no browser heap, GPU, remote PostgreSQL memory, network
  buffer attribution, production WSGI worker pool or multi-user concurrency test.
- Harness/client, sampling, snapshot and fixture memory share the Python process.
  Snapshot overhead is substantial; raw RSS is not uninstrumented production RSS.
- One pilot/two comparable trials and five read cycles are short observations,
  not proof of long-term leak freedom or statistical population conclusions.
- Requests are sequential, automatic and fast. Synthetic reasoning lengths and
  history sizes are controlled; no participant behavior or learning outcome is
  inferred. Profiling overhead invalidates timing as an uninstrumented benchmark.
- History scaling benchmark does not include database retrieval or HTML rendering;
  the real route exercise covers only one session per learner.
- The refined scenario copy can differ in body length from the normal stored
  corpus. No deployment/activation or historical stimulus replacement occurred.
- Profile success does not close pending Milestone 6 regression/browser checks.
  The earlier test checkpoint remains 126 distinct passes, one infrastructure-
  blocked case and 32 database cases not rerun. Those tests were not rerun here.
- The initial baseline did not change application code. The subsequent local
  dashboard-only optimization is documented below. No version change, Git action,
  release, deployment or production operation was performed. Existing
  .env.example edits remain untouched.


## Authorized follow-up: dashboard projection optimization

The user subsequently authorized a safe, measurable optimization. Inspection
confirmed that the dashboard called `learner_history`, loading all session fields
and full response rows (including reasoning, subjects and learning metadata), then
building detailed per-response dictionaries, error summaries and difficulty
breakdowns. Its template needs only counts, three overall metrics, the latest
completed link, in-progress count and the latest measurable-session accuracy
change. Those detailed structures are unnecessary for this endpoint.

### Implemented changes and preservation

- Added `performance.dashboard_summary`: PostgreSQL aggregates session/response
  counts, correctness and confidence, and returns at most two recent measurable
  session statistics plus a latest-session ID. No reasoning, subjects, plans or
  learning-objective payloads are retrieved for dashboard totals.
- Response times alone are streamed in batches of **128 numeric rows** through a
  named cursor into the existing `statistics.mean` algorithm. This preserves its
  floating-point semantics rather than replacing it with a potentially different
  SQL floating-point average. The cursor closes before the connection.
- The dashboard uses a read-only repeatable-read snapshot across its summary and
  time queries. Counts and averages therefore describe the same database state.
- The template renders an integer in-progress count instead of counting a list
  of detailed session objects. Visible text, formatting and links are retained.
- All existing detailed results/history, scoring, mistake summaries, adaptive
  thresholds, assignment rules, quotas, pair exclusions and response-saving
  functions remain unchanged. No schema migration or historical rewrite is used.
- Server-side aggregate/cursor work still consumes database resources, which were
  not profiled. This is a Python-client memory optimization, not elimination of
  history scanning or a database-memory optimization. Named cursor iteration can
  add network round trips. See [Psycopg cursor documentation](https://www.psycopg.org/psycopg3/docs/advanced/cursors.html).

### Controlled before/after methodology

The harness now accepts `--application-root`, `--source-label` and
`--history-sessions`. Baseline code was exported with `git archive` from the exact
committed v0.6.0 source into `/private/tmp/phishsense-memory-v060-source`, without
.git, actual .env, accounts or database files. The same workspace profiler script
then ran the archived baseline and current optimized source in separate fresh
processes, using the same versions, tracing depth, sample interval, 27-scenario
fixture, two real synthetic group workflows, and five mixed read cycles.

Both variants first complete one ten-response session per group. The harness then
adds **100 historical synthetic sessions/1,000 responses** to the experimental
fixture user. The measured dashboard therefore sees **101 completed sessions and
1,010 responses**; the whole temporary schema contains 102 sessions and 1,020
responses. Fixture reasoning is about 400 characters per generated response,
confidence is 3, and response times are controlled. Added historical rows are
analytics fixtures, not a claim to have run 100 more interactive sessions. Their
insertion is separately measured and excluded from dashboard-request peaks.

Three dashboard requests at fixed history size are measured with GC between
requests. They are repeated requests within **one independent process per
variant**, not three independent trials or a statistical confidence study. Scenario
selection may choose different eligible IDs; counts, class quotas, history sizes,
reasoning-generation rules and response metrics are controlled. Each run creates
and removes only its own TEST schema. Actual production connections are blocked.

Usable evidence:

| Variant | Evidence directory | Completed | Own schema removed |
|---|---|---|---|
| Exact v0.6.0 baseline | `/private/tmp/phishsense-memory-compare-baseline-B` | Yes, 60.504 s | Yes |
| Local optimized dashboard | `/private/tmp/phishsense-memory-compare-optimized-A` | Yes, 60.118 s | Yes |

Both JSON files record identical profiler-script hashes and separate hashes for
app.py, performance.py and the dashboard template. Measured profiler source copies
are retained beside each run. An earlier attempt in `...compare-baseline-A`
stopped on an instrumentation-only AttributeError: rowcount belongs to the cursor
returned by execute, not its connection. It cleaned its schema, was corrected,
and is excluded from all before/after statistics. This was not an application
assertion failure or a Supabase connection refusal.

### Results: measurable temporary-allocation reduction

| Metric | Baseline | Optimized | Interpretation |
|---|---:|---:|---|
| Median incremental dashboard peak, 101 sessions | 2.9456 MiB | 0.1139 MiB | **96.13% reduction**, about 2.832 MiB avoided |
| Median absolute traced dashboard peak | 26.7899 MiB | 23.9571 MiB | About 10.57% lower at this operation's peak |
| Incremental dashboard peak, one completed session | 0.0397 MiB | 0.0287 MiB | About 11.3 KiB lower; small absolute benefit |
| Final traced Python current after GC | 23.7671 MiB | 23.7716 MiB | No improvement; approximately 4.6 KiB higher |
| Fixed-data cycle 1→5 post-GC retained growth | 27.955 KiB | 27.443 KiB | Effectively unchanged; not evidence of a leak fix |
| Maximum absolute peak across mixed read cycles | 26.8459 MiB | 26.8965 MiB | No workload-wide peak improvement; detailed history still materializes |
| Final process RSS | 93.0312 MiB | 88.8906 MiB | Lower observed value, **not an attributable/generalized RSS improvement** |
| Median scaled dashboard duration under profiling | 0.597 s | 0.675 s | Slightly slower observed; not a controlled latency benchmark |

All three large-history requests independently showed the same direction:
baseline incremental peaks 2.9456, 2.9476 and 2.9454 MiB versus 0.1139 MiB in each
optimized request. The effect is large relative to request-to-request variation,
but the process-level sample size is one per variant. The **96.13% figure applies
only to incremental dashboard Python allocation**, not all process memory, total
allocations over time, all endpoints, or production resources.

RSS varied during each run by substantially more than the approximately 4.14 MiB
final difference. Native allocations, snapshot overhead, allocator/OS behavior and
uncontrolled system state prevent a causal RSS claim. Retained Python memory was
not reduced, and history/results behavior was deliberately unchanged. The mixed
workload still peaks on detailed history operations. The original baseline did
not establish a leak; this is removal of avoidable temporary materialization.

The observed 78 ms median duration increase is consistent with possible extra
cursor FETCH/DECLARE/CLOSE work, but network/system variation and tracing prevent
attribution. No latency gain is claimed. For the intended small capstone history,
the memory saving is modest; for expanded histories the lower temporary footprint
is measurable. An uninstrumented latency/DB-resource study would be needed before
making a production throughput claim. No additional optimization is forced here.

### Regression evidence

- Initial guarded TEST run: **23 passed** (63.51 s), covering new equivalence and
  projection tests, existing dashboard cases, performance/history/completion and
  recurring-mistake regressions.
- Strengthened follow-up: **4 passed** (17.62 s), including own assessment/zero-
  response exclusion, long reasoning and multiple cursor batches, plus login/
  logout and cross-learner training isolation. Two cases overlap the first run.
  Together there are **25 distinct targeted passing cases**.
- Offline subset: **105 passed**, 56 database cases deliberately deselected,
  zero skips (0.31 s). Some cases overlap the targeted runs; do not sum counts.
- Equivalence assertions use exact comparisons for all displayed metrics against
  the original learner_history calculations, including floating-point response
  times, uneven session lengths, ties, partial legacy sessions, completed empty
  sessions, foreign users and assessments. Before/after database table snapshots
  assert read-only behavior in the tests.
- The profile workflows also assert experimental promotion after five correct
  baseline answers, fixed control progression despite incorrect responses,
  ten-item completion and 5/5 balance for the actual completed workflows.
- Both test runs reported zero newly remaining automated schemas. Both completed
  profiles and the rejected harness attempt verified removal of their own review
  schemas. Existing review/manual resources were preserved.

This is targeted validation of a local optimization, not completion of the
outstanding Milestone 6 full regression/browser work. The suite now collects 161
cases because two dashboard cases were added; the published milestone's 126-pass
checkpoint remains historical evidence for the pre-optimization build. No full
161-case pass is asserted. No production connection or fresh production hash
comparison was performed.

### Reproduction and screenshots

Run from the project root. Create a fresh baseline source directory (do not
extract over an existing directory), then profile the two variants sequentially:

```bash
COMPARE_ROOT="$(mktemp -d /private/tmp/phishsense-memory-compare.XXXXXX)"
mkdir "$COMPARE_ROOT/source"
git archive 7069467d2eb82fe24c2e91e4ffedb0eedbf69a32 | tar -x -C "$COMPARE_ROOT/source"
.venv/bin/python -X tracemalloc=5 scripts/profile_memory.py \
  --application-root "$COMPARE_ROOT/source" --source-label baseline-v060 \
  --history-sessions 100 --read-repeats 5 --output "$COMPARE_ROOT/baseline"
```

Only after the baseline reports completed status and successful own-schema
cleanup, run:

```bash
.venv/bin/python -X tracemalloc=5 scripts/profile_memory.py \
  --source-label optimized-working-tree --history-sessions 100 --read-repeats 5 \
  --output "$COMPARE_ROOT/optimized"
.venv/bin/python scripts/compare_memory_profiles.py \
  --baseline "$COMPARE_ROOT/baseline" --optimized "$COMPARE_ROOT/optimized" \
  --output "$COMPARE_ROOT/comparison"
open "$COMPARE_ROOT/comparison/dashboard_peak.html"
open "$COMPARE_ROOT/comparison/retained_rss.html"
```

The comparison script reads files only. It verifies completed status, matching
harness hashes and the expected history/response counts before producing its
comparison.json and two HTML evidence views. On a connection error, preserve
partial artifacts and stop; never fall back to production or reset other schemas.
No real secrets are copied into the source archive or report.

New actual screenshot artifacts:

- `/private/tmp/phishsense-memory-dashboard-comparison/dashboard_peak.png`:
  before/after allocation bars, absolute/incremental peaks and timing tradeoff.
- `/private/tmp/phishsense-memory-dashboard-comparison/retained_rss.png`:
  retained-memory/RSS comparison and the explicit limits on improvement claims.
- Raw phase, timeline and allocation HTML/CSV/snapshots remain beside each run.

Capture these views with the previously documented Chrome/macOS procedure, using
1440×1200 for these comparison pages. Include the sample-size and scope captions;
do not crop away the distinction between incremental allocation and process RSS.
The screenshot values are computed from the saved profiler data, not estimates.

### Local scope and final conclusion

Changed application files: app.py, performance.py, templates/dashboard.html.
Added regression coverage: tests/test_dashboard_memory.py. Measurement tooling:
scripts/profile_memory.py and scripts/compare_memory_profiles.py. This report is
updated; generated outputs stay outside Git. Existing .env.example changes remain
untouched. VERSION remains 0.6.0; no schema, approved scenario, adaptive rule,
research assignment, real historical record, commit, push, tag, release or
deployment change occurred.

**Implemented improvement supported by measurements:** avoid loading detailed
history merely to show dashboard totals, reducing the tested large-history
operation's incremental Python allocation by approximately 96%. **Not supported:**
a claim of reduced retained memory, a fixed leak, lower overall workload peak,
reliably lower RSS, faster dashboard latency or production-scale improvement.
