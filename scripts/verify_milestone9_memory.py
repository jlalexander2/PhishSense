"""T54: repeated matched synthetic memory profiles; exact TEST guards in harness.

Only file-based source controls differ. No app optimization, production query,
automatic retry, or misleading historical-build label is introduced.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import database  # Load local configuration, never connects at import.
from validation_support import require_test_target


def measurements(path):
    data=json.loads((path/'measurements.json').read_text())
    m=data['metadata'];assert m['status']=='completed' and m['schema_removed'] and m['owned_schema']
    assert m['recorded_responses']==1020 and m['generated_history_sessions']==100
    p={x['phase']:x for x in data['phases']}
    return dict(metadata=m,
        incremental_peak_mib=statistics.median(p['scaled_dashboard_'+str(i)]['python_peak_increment_mib'] for i in range(1,4)),
        absolute_peak_mib=statistics.median(p['scaled_dashboard_'+str(i)]['python_phase_peak_mib'] for i in range(1,4)),
        duration_seconds=statistics.median(p['scaled_dashboard_'+str(i)]['duration_seconds'] for i in range(1,4)),
        retained_mib=p['final_after_gc']['python_current_mib'],rss_mib=p['final_after_gc']['rss_mib'],
        mixed_read_peak_mib=max(p['fixed_data_read_cycle_'+str(i)]['python_phase_peak_mib'] for i in range(1,6)),
        read_growth_kib=1024*(p['read_cycle_5_after_gc']['python_current_mib']-p['read_cycle_1_after_gc']['python_current_mib']))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshots',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--pairs',type=int,default=3)
    parser.add_argument('--cooldown',type=int,default=60)
    args=parser.parse_args()
    if not 1<=args.pairs<=5 or args.cooldown<60:raise ValueError('Use 1–5 pairs and at least 60 seconds cooldown')
    require_test_target()  # Distinct project identity check; harness verifies live TLS.
    snapshot=json.loads((args.snapshots/'snapshot_manifest.json').read_text())
    assert snapshot['changed_control_files']==['performance.py']
    for name in snapshot['source_hashes']:
        if name!='performance.py':assert (args.snapshots/'control'/name).read_bytes()==(args.snapshots/'optimized'/name).read_bytes()
    args.output.mkdir(mode=0o700,parents=True,exist_ok=False);args.output.chmod(0o700)
    report=dict(status='incomplete',pairs=[],runs=[],cooldown_seconds=args.cooldown,
        comparison='Unreleased current features: materialized history control vs bounded dashboard; not two historical releases',
        snapshot_manifest=str(args.snapshots/'snapshot_manifest.json'),limitations=[
            'tracemalloc excludes some native allocations; RSS includes allocator/profiler effects.',
            'Three independent processes per variant are descriptive, not a population-level causal RSS analysis.',
            'Synthetic non-research history fixtures; no participant records or DB-server memory measured.',
            'Both variants include the current attachment/gamification features.'])
    def save():(args.output/'comparison.json').write_text(json.dumps(report,indent=2))
    save();expected_hash=hashlib.sha256((ROOT/'scripts/profile_memory.py').read_bytes()).hexdigest()
    for pair in range(1,args.pairs+1):
        order=('control','optimized') if pair%2 else ('optimized','control')
        for variant in order:
            if report['runs']:
                print('Memory profile cooldown: 60 seconds.',flush=True)
                time.sleep(args.cooldown/2);print('Memory profile cooldown: halfway.',flush=True);time.sleep(args.cooldown/2)
            path=args.output/(f'pair-{pair}-'+variant)
            print('Starting independent memory profile:',pair,variant,flush=True)
            result=subprocess.run([sys.executable,'-X','tracemalloc=5',str(ROOT/'scripts/profile_memory.py'),
                '--application-root',str(args.snapshots/variant),'--output',str(path),'--history-sessions','100',
                '--read-repeats','5','--source-label',f'M9-pair-{pair}-{variant}'],cwd=ROOT)
            if result.returncode:
                report['failed_run']=dict(pair=pair,variant=variant,path=str(path));save()
                print('Profiling stopped on first failure; no retry. Preserve private ownership metadata.',flush=True)
                return 1
            data=measurements(path)
            assert data['metadata']['profiler_script_sha256']==expected_hash
            report['runs'].append(dict(pair=pair,variant=variant,path=str(path),**data));save()
        pair_runs={r['variant']:r for r in report['runs'] if r['pair']==pair}
        assert pair_runs['control']['metadata']['application_sha256']['app.py']==pair_runs['optimized']['metadata']['application_sha256']['app.py']
        assert pair_runs['control']['metadata']['application_sha256']['templates/dashboard.html']==pair_runs['optimized']['metadata']['application_sha256']['templates/dashboard.html']
        report['pairs'].append(dict(pair=pair,incremental_peak_reduction_percent=100*(1-pair_runs['optimized']['incremental_peak_mib']/pair_runs['control']['incremental_peak_mib'])))
        save()
    keys=('incremental_peak_mib','absolute_peak_mib','duration_seconds','retained_mib','rss_mib','mixed_read_peak_mib','read_growth_kib')
    report['summary']={variant:{key:dict(median=statistics.median(r[key] for r in report['runs'] if r['variant']==variant),
        minimum=min(r[key] for r in report['runs'] if r['variant']==variant),maximum=max(r[key] for r in report['runs'] if r['variant']==variant)) for key in keys} for variant in ('control','optimized')}
    report['status']='completed';save()
    print('Matched memory profiles complete. Private measurements:',args.output,flush=True)
    return 0


if __name__=='__main__':
    try:raise SystemExit(main())
    except Exception as error:
        print('Memory verification stopped; error type:',type(error).__name__,flush=True)
        raise SystemExit(1)
