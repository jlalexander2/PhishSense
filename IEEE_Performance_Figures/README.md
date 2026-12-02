# Reviewed performance figures

These five screenshots preserve the historical v0.6.0 synthetic profiling study
and dashboard optimization comparison. They are included as evidence in v0.7.0,
not newly measured v0.7.0 resource results. No participant records or credentials
are shown. See ../PERFORMANCE_TESTING_MEMORY.md for methods and limitations.

| Figure | File |
|---|---|
| Baseline lifecycle timeline | november-memory-timeline.png |
| Baseline operation-level measurements | baseline_operation_level_memory_measurements.png |
| Baseline allocation attribution | baseline_retained_allocation_attribution.png |
| Dashboard peak-allocation comparison | november-dashboard-optimization.png |
| Retained memory and RSS comparison | optimization_retained_memory_and_rss_comparison.png |

The measured 96.1% reduction concerns incremental dashboard Python allocation,
not total-process memory. No retained-memory/RSS improvement or leak fix was
established. Raw temporary profiling artifacts and duplicate convenience copies
are not included; historical temporary paths in the report are provenance
references, not a guarantee that those OS-managed files remain available.
