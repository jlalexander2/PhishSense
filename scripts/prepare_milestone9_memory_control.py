"""File-only matched memory control; never imports the app or connects to a DB.

Copies current tracked source to two PRIVATE snapshots. The control substitutes
only dashboard_summary with the former full-history materialization approach.
Both snapshots preserve current features/data/templates. This is a benchmark
control, not a historical committed build or production application modification.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[1]
CONTROL='''def dashboard_summary(conn, user_id):
    """Benchmark-only materialized history control, matching the current UI fields."""
    data = learner_history(conn, user_id)
    data['in_progress_count'] = len(data['in_progress'])
    latest = data['completed_sessions'][-1] if data['completed_sessions'] else None
    data['latest'] = dict(session_id=latest['session_id']) if latest else None
    # Retain the legacy rows through rendering, as the pre-optimization dashboard did.
    return data
'''


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();args.output.mkdir(mode=0o700,parents=True,exist_ok=False)
    paths=subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0')
    allowed={'.py','.sql','.html','.css','.js','.json','.jsonl'}
    hashes={}
    for name in paths:
        if not name or (Path(name).suffix not in allowed and name!='VERSION'):continue
        if any(part.startswith('.') for part in Path(name).parts):continue
        source=ROOT/name
        if not source.is_file() or source.is_symlink():continue
        data=source.read_bytes();hashes[name]=hashlib.sha256(data).hexdigest()
        for variant in ('control','optimized'):
            destination=args.output/variant/name;destination.parent.mkdir(parents=True,exist_ok=True)
            destination.write_bytes(data)
    path=args.output/'control/performance.py';text=path.read_text();lines=text.splitlines(keepends=True)
    function=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name=='dashboard_summary')
    lines[function.lineno-1:function.end_lineno]=[CONTROL]
    path.write_text(''.join(lines));compile(path.read_text(),str(path),'exec')
    different=[name for name in hashes if (args.output/'control'/name).read_bytes()!=(args.output/'optimized'/name).read_bytes()]
    assert different==['performance.py']
    assert not list(args.output.rglob('.env'))
    metadata=dict(kind='same-version materialized-history control vs bounded dashboard',
        source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        current_version=(ROOT/'VERSION').read_text().strip(),source_hashes=hashes,
        changed_control_files=different,control_performance_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        warning='Synthetic benchmark control only; not a release, no production credentials/data copied.')
    (args.output/'snapshot_manifest.json').write_text(json.dumps(metadata,indent=2))
    print('Private source snapshots prepared; only control performance.py differs:',args.output)


if __name__=='__main__':main()
