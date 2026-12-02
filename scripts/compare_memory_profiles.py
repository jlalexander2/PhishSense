"""Compare saved tracemalloc evidence; file-only, no application/DB imports."""
import argparse
import html
import json
import statistics
from pathlib import Path


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline',type=Path,required=True)
    parser.add_argument('--optimized',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    sources=[json.loads((p/'measurements.json').read_text()) for p in (args.baseline,args.optimized)]
    for d in sources:
        assert d['metadata']['status']=='completed' and d['metadata']['schema_removed']
        assert d['metadata']['history_sessions_requested']==100
        assert d['metadata']['recorded_responses']==1020
    assert sources[0]['metadata']['profiler_script_sha256']==sources[1]['metadata']['profiler_script_sha256']
    def summary(d):
        p={r['phase']:r for r in d['phases']}
        names=['scaled_dashboard_'+str(i) for i in range(1,4)]
        return dict(label=d['metadata']['source_label'],
            median_incremental_peak_mib=statistics.median(p[n]['python_peak_increment_mib'] for n in names),
            median_absolute_peak_mib=statistics.median(p[n]['python_phase_peak_mib'] for n in names),
            median_request_seconds=statistics.median(p[n]['duration_seconds'] for n in names),
            small_history_incremental_peak_mib=p['experimental_dashboard_completed']['python_peak_increment_mib'],
            final_python_mib=p['final_after_gc']['python_current_mib'],
            final_rss_mib=p['final_after_gc']['rss_mib'],
            mixed_read_absolute_peak_mib=max(p['fixed_data_read_cycle_'+str(i)]['python_phase_peak_mib'] for i in range(1,6)),
            read_retained_growth_kib=1024*(p['read_cycle_5_after_gc']['python_current_mib']-p['read_cycle_1_after_gc']['python_current_mib']))
    before,after=map(summary,sources)
    reduction=100*(1-after['median_incremental_peak_mib']/before['median_incremental_peak_mib'])
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/'comparison.json').write_text(json.dumps(dict(baseline=before,optimized=after,
        incremental_peak_reduction_percent=reduction,independent_processes_per_variant=1,requests_per_variant=3),indent=2))
    style='body{font:18px system-ui;background:#f4f7fb;color:#172638;margin:32px}main{max-width:1260px;margin:auto}h1{font-size:30px}table{border-collapse:collapse;background:white;width:100%}td,th{border:1px solid #ccd6e2;padding:12px;text-align:left}p{line-height:1.5}.bar{background:#176aca;height:30px;margin:8px 0}.box{padding:20px;background:white;border:1px solid #ccd6e2}'
    versions=' / '.join(html.escape(str(d['metadata'].get('version','unversioned'))) for d in sources)
    prefix='<meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src \'none\';style-src \'unsafe-inline\'"><style>'+style+'</style><main><h1>PhishSense '+versions+' — dashboard memory optimization</h1><p>Actual tracemalloc data · exact committed baseline vs local optimization · same harness<br>Target learner: 101 completed sessions / 1,010 responses · 100 additional synthetic history sessions<br>One fresh process per variant, three dashboard requests each. MiB = 1,048,576 bytes.</p>'
    def table(keys):
        return '<table><tr><th>Measurement</th><th>Baseline</th><th>Optimized</th></tr>'+''.join('<tr><td>'+html.escape(label)+'</td><td>'+str(before[key])+'</td><td>'+str(after[key])+'</td></tr>' for key,label in keys)+'</table>'
    text=prefix+'<h2>Temporary Python allocation: '+f'{reduction:.1f}% lower incremental peak'+'</h2><div class="box">Baseline: '+f'{before["median_incremental_peak_mib"]:.4f} MiB'+'<div class="bar" style="width:100%"></div>Optimized: '+f'{after["median_incremental_peak_mib"]:.4f} MiB'+'<div class="bar" style="width:'+f'{100-reduction:.2f}'+'%"></div></div>'
    text+=table([('median_incremental_peak_mib','Median incremental dashboard peak (MiB)'),('median_absolute_peak_mib','Median absolute dashboard peak (MiB)'),('small_history_incremental_peak_mib','One-session dashboard incremental peak (MiB)'),('median_request_seconds','Median profiled dashboard duration (s)')])
    text+='<p>The reported percentage applies only to additional Python allocation during this dashboard operation. It is not a total-process memory reduction. The named time cursor reduces client materialization but adds database round trips; the profiled duration was slightly higher.</p><p>Counts and weighted results are regression-tested against the original history calculations. Production was blocked; all own schemas were removed.</p></main>'
    (args.output/'dashboard_peak.html').write_text(text)
    text=prefix+'<h2>Retained memory and RSS: no established improvement</h2>'+table([('final_python_mib','Final Python current after GC (MiB)'),('read_retained_growth_kib','Read-cycle 1 → 5 post-GC growth (KiB)'),('final_rss_mib','Final process RSS (MiB)'),('mixed_read_absolute_peak_mib','Largest mixed-read Python peak (MiB)')])
    text+='<p>Retained Python memory is effectively unchanged. The mixed workload still materializes detailed history, so its peak is not improved. RSS includes native allocations, allocator retention, test-client and profiler effects; one process pair is insufficient to attribute its lower final value to this code change.</p><p>No leak was established in the original baseline. This optimization reduces avoidable temporary dashboard allocations; it is not a demonstrated leak fix. Database-server resource consumption and uninstrumented latency were not measured.</p></main>'
    (args.output/'retained_rss.html').write_text(text)
    print('File-only comparison complete; incremental dashboard peak reduction:',round(reduction,2),'percent.')

if __name__=='__main__':main()
