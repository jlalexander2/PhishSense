# Milestone 9 — Dashboard Memory and Stability Verification

Actual measurements, December 10, 2026. No application optimization or version
change was made. These are unreleased Milestone 9 working-tree measurements with
VERSION 0.8.0; they do not retroactively replace the historical v0.6.0 study.

## Method

Python tracemalloc (five frames, 100 ms timeline sampling) starts before app imports;
process RSS is sampled separately with macOS ps/resource. Six independent Python
processes form three matched pairs, alternating control/optimized then optimized/
control then control/optimized, with 60-second cooldowns. Each completes both
training conditions using synthetic accounts in its own TEST schema, then adds
100 synthetic completed history sessions: 1,020 total responses, with the target
learner holding 101 sessions/1,010 responses. Three dashboard reads and five
mixed dashboard/history/results cycles are recorded per process.

The control is a private copy of current source that substitutes only
performance.dashboard_summary with the former full-history materialization
approach. Required displayed metrics are identical; it retains legacy detailed
rows through rendering. The optimized snapshot uses the bounded projection.
Both snapshots contain current attachment/gamification/data/schema features; the
file-only manifest verifies performance.py is the sole difference. This is a
matched implementation control, not a falsely labeled older committed build.
No environment files, participant data or databases are copied to snapshots.

All native connections use the explicitly distinct disposable TEST project,
verify-full TLS and exact routing guards. Each held owner removes only its UUID
schema. Six recorded cleanup results are confirmed; final independent inventory
is documented in MILESTONE9.md. No production connection or migration occurred.

## Results

Entries show median across three independent processes per variant, with range.
MiB = 1,048,576 bytes. Median per-process dashboard values use three requests.

| Measurement | Materialized-history control | Bounded projection |
|---|---|---|
| Incremental dashboard peak (MiB) | 2.9445 (2.9442–2.9922) | 0.1142 (0.1137–0.1142) |
| Absolute dashboard peak (MiB) | 26.9097 (26.9063–26.9939) | 24.1260 (24.0893–24.1324) |
| Final traced memory after GC (MiB) | 23.8807 (23.8783–23.9392) | 23.9529 (23.8967–23.9565) |
| Final process RSS (MiB) | 119.2500 (94.4375–142.3438) | 140.8438 (93.4375–144.8594) |
| Instrumented dashboard duration (s) | 0.5160 (0.4780–1.3060) | 1.1510 (0.5190–1.1910) |
| Mixed-read absolute peak (MiB) | 26.9644 (26.9609–27.0638) | 27.0471 (26.9890–27.1058) |
| Read cycle 1–5 retained growth (KiB) | 26.4192 (26.3168–40.3456) | 37.6832 (26.3168–41.8816) |

| Pair | Incremental dashboard peak reduction |
|---|---|
| 1 | 96.12% |
| 2 | 96.14% |
| 3 | 96.18% |

The median incremental peak fell from **2.9445 MiB to 0.1142 MiB**, approximately
**96.1% lower** in this synthetic workload. This confirms the existing optimization
still reduces avoidable temporary dashboard allocation after later features.
It is not a 96.1% total-process memory reduction or a demonstrated leak fix.

Retained traced memory and RSS show **no established improvement**. RSS ranges
vary substantially and overlap; allocator/native/profiler/OS effects cannot be
attributed to this code from three pairs. Fixed-data read retention is small but
nonzero and includes framework/profiler caching; this is not sufficient evidence
of a leak. Mixed reads still materialize detailed history and retain similar peaks.

The bounded cursor had a higher instrumented median request duration, **1.151 s
versus 0.516 s**. Streaming trades extra database round trips for bounded Python
materialization. No new SLA or production latency is inferred, and no tuning is
silently implemented to force an overall improvement claim. Any cursor-size/
query tuning should be separately reviewed and measured against both memory and
latency. Existing display-metric equivalence and workflow tests protect accuracy.

## Evidence and reproducibility

Private raw data: /private/tmp/phishsense-m9-memory-check-01/comparison.json and
pair-N-control / pair-N-optimized subdirectories (measurements.json, CSV timeline/
phases, allocation attribution and HTML reports). The snapshot manifest resides
under /private/tmp/phishsense-m9-memory-snapshots. Source hashes, harness hashes,
versions, row counts and owned schema names are retained. Raw artifacts stay
outside Git; OS temporary storage may be cleared, so retain private copies if
needed for the deliverable. Existing IEEE figures/report remain unchanged.

```bash
.venv/bin/python scripts/prepare_milestone9_memory_control.py \
  --output /private/tmp/phishsense-m9-memory-snapshots-new
.venv/bin/python scripts/verify_milestone9_memory.py \
  --snapshots /private/tmp/phishsense-m9-memory-snapshots-new \
  --output /private/tmp/phishsense-m9-memory-evidence-new --pairs 3 --cooldown 60
```

Output paths must be new. Preserve local TEST_DATABASE_URL and trust configuration;
never paste credentials into commands or point the harness at production. No
automatic retry, application pooling, TLS downgrade or production schema change
is part of this verification. Broader OS load was not controlled as in a laboratory;
backend server memory and uninstrumented production response times were not measured.


The source snapshots preceded subsequent contrast-color and focus/ARIA-only
accessibility repairs. The dashboard function, dashboard template, data and
algorithm were not changed by those repairs. These measurements describe the
recorded snapshots; they are not a new post-repair whole-application benchmark.
Final current-build dashboard metric-equivalence/bounded-cursor tests passed,
and the browser checks compare projected and detailed-history statistics exactly.
