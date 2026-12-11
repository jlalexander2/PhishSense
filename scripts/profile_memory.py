"""Local tracemalloc lifecycle profiling; disposable TEST only, no production access.

Run with Python -X tracemalloc=5. Output contains aggregate memory/allocation data,
not scenario contents, credentials or participant records. No application changes.
"""
import argparse
import contextlib
import csv
import gc
import html
import hashlib
import json
import os
import platform
import resource
import secrets
import subprocess
import sys
import threading
import time
import tracemalloc
import uuid
from datetime import datetime, timezone
from pathlib import Path

HARNESS_ROOT = Path(__file__).resolve().parents[1]
ROOT = HARNESS_ROOT
sys.path.insert(0, str(ROOT))
MIB = 1024 * 1024


def safe_name(filename):
    try:
        return str(Path(filename).relative_to(ROOT))
    except ValueError:
        return Path(filename).name


class Recorder:
    def __init__(self, output):
        self.output = output
        self.start = time.monotonic()
        self.samples, self.phases = [], []
        self.stop = threading.Event()
        self.thread = threading.Thread(target=self.sample_loop, daemon=True)
        self.thread.start()
        self.mark('interpreter_and_profiler_start')

    def sample_loop(self):
        while not self.stop.wait(.1):
            current, _ = tracemalloc.get_traced_memory()
            self.samples.append((time.monotonic()-self.start, current / MIB))

    def mark(self, label, elapsed=0, state='completed', start_memory=None):
        current, peak = tracemalloc.get_traced_memory()
        try:
            rss = int(subprocess.check_output(['ps', '-o', 'rss=', '-p', str(os.getpid())])) * 1024 / MIB
        except Exception:
            rss = None
        high = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        high = high / MIB if platform.system() == 'Darwin' else high * 1024 / MIB
        row = dict(phase=label, state=state, seconds=round(time.monotonic()-self.start,3),
                   duration_seconds=round(elapsed,3), python_current_mib=round(current/MIB,4),
                   python_phase_peak_mib=round(peak/MIB,4), rss_mib=round(rss,4) if rss else None,
                   process_high_water_mib=round(high,4), trace_metadata_mib=round(tracemalloc.get_tracemalloc_memory()/MIB,4),
                   python_start_mib=round(start_memory/MIB,4) if start_memory is not None else None,
                   python_peak_increment_mib=round(max(0,peak-start_memory)/MIB,4) if start_memory is not None else None)
        self.phases.append(row)
        print(f"{label}: Python {current/MIB:.2f} MiB; phase peak {peak/MIB:.2f} MiB; RSS {rss:.2f} MiB" if rss else label, flush=True)

    @contextlib.contextmanager
    def phase(self, label):
        tracemalloc.reset_peak()
        start = time.monotonic()
        start_memory=tracemalloc.get_traced_memory()[0]
        try:
            yield
        except Exception:
            self.mark(label,time.monotonic()-start,'failed',start_memory)
            raise
        else:
            self.mark(label,time.monotonic()-start,start_memory=start_memory)

    def snapshot(self, name):
        snapshot = tracemalloc.take_snapshot()
        snapshot.dump(str(self.output/(name+'.snapshot')))
        del snapshot
        gc.collect()

    def finish(self, metadata):
        self.stop.set()
        self.thread.join()
        gc.collect()
        self.mark('final_after_gc')
        self.snapshot('final')
        allocations = []
        final = tracemalloc.Snapshot.load(str(self.output/'final.snapshot'))
        baseline_path = self.output/'warm.snapshot'
        if baseline_path.exists():
            baseline = tracemalloc.Snapshot.load(str(baseline_path))
            for stat in final.compare_to(baseline,'lineno')[:20]:
                frame = stat.traceback[0]
                allocations.append(dict(file=safe_name(frame.filename),line=frame.lineno,
                    retained_kib=round(stat.size_diff/1024,3),count_diff=stat.count_diff))
        data = dict(metadata=metadata,phases=self.phases,allocations_since_warm=allocations)
        (self.output/'measurements.json').write_text(json.dumps(data,indent=2))
        with (self.output/'phases.csv').open('w') as f:
            w=csv.DictWriter(f,fieldnames=list(self.phases[0]));w.writeheader();w.writerows(self.phases)
        with (self.output/'timeline.csv').open('w') as f:
            w=csv.writer(f);w.writerow(('seconds','python_current_mib'));w.writerows(self.samples)
        render_reports(self.output,data,self.samples)


def render_reports(output,data,samples):
    esc=lambda v:html.escape(str(v))
    style='body{font:17px system-ui;margin:32px;color:#172638;background:#f4f7fb}main{max-width:1400px;margin:auto}table{border-collapse:collapse;background:white;width:100%;font-size:14px}td,th{padding:9px;border:1px solid #d0d9e4;text-align:left}h1{font-size:30px}p{line-height:1.5}svg{background:white;border:1px solid #d0d9e4}code{font-size:14px}'
    prefix='<meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src \'none\';style-src \'unsafe-inline\'"><style>'+style+'</style><main><h1>PhishSense v'+esc(data['metadata']['version'])+' — actual tracemalloc measurements</h1>'
    caption='<p>Single-process synthetic Flask workload · Python '+esc(data['metadata']['python'])+' · '+esc(data['metadata']['status'])+'<br>Python allocations sampled every 100 ms; RSS includes native allocations and profiler overhead. MiB = 1,048,576 bytes.</p>'
    nav='<p><a href="overview.html">Timeline</a> · <a href="phases.html">Lifecycle measurements</a> · <a href="allocations.html">Retained allocation attribution</a></p>'
    if samples:
        maximum=max(y for x,y in samples)*1.05 or 1;end=max(x for x,y in samples) or 1
        stride=max(1,len(samples)//1200)
        points=' '.join(f'{70+x/end*1140:.1f},{470-y/maximum*380:.1f}' for x,y in samples[::stride])
        chart=f'<svg width="1280" height="540" viewBox="0 0 1280 540"><text x="20" y="30">Tracked Python memory (MiB)</text><text x="15" y="90">{maximum:.1f}</text><text x="40" y="470">0</text><path d="M70 80V470H1210" fill="none" stroke="#65758b"/><polyline points="{points}" fill="none" stroke="#176aca" stroke-width="2"/><text x="70" y="505">0 s</text><text x="1080" y="505">{end:.1f} s</text></svg>'
    else:chart='<p>No sampled timeline available.</p>'
    (output/'overview.html').write_text(prefix+caption+nav+chart+'<p>Source: timeline.csv and measurements.json. No simulated profiler values. Full lifecycle is completed only when status says completed.</p></main>')
    headings=('phase','state','duration_seconds','python_current_mib','python_phase_peak_mib','python_peak_increment_mib','rss_mib','process_high_water_mib','trace_metadata_mib')
    rows=''.join('<tr>'+''.join('<td>'+esc(row[k])+'</td>' for k in headings)+'</tr>' for row in data['phases'])
    (output/'phases.html').write_text(prefix+caption+nav+'<table><tr>'+''.join('<th>'+esc(h)+'</th>' for h in headings)+'</tr>'+rows+'</table><p>Phase peak is absolute traced memory during that phase, not additional memory. RSS is sampled at phase endpoints; process high-water is cumulative, not a phase peak.</p></main>')
    rows=''.join('<tr>'+''.join('<td>'+esc(row[k])+'</td>' for k in ('file','line','retained_kib','count_diff'))+'</tr>' for row in data['allocations_since_warm'])
    (output/'allocations.html').write_text(prefix+caption+nav+'<h2>Final minus warm snapshot — largest retained allocation differences</h2><table><tr><th>File</th><th>Line</th><th>KiB difference</th><th>Allocation count difference</th></tr>'+rows+'</table><p>Includes framework caching, profiler instrumentation and test-client allocations. Retained growth alone does not prove a leak. Snapshots contain allocation locations, not Python object values.</p></main>')


def get_page(client,path,expected=200,**kwargs):
    response=client.get(path,**kwargs)
    try:assert response.status_code==expected, 'Unexpected GET status'
    finally:response.close()


def account_post(client,path,payload):
    get_page(client,path)
    with client.session_transaction() as state:token=state['auth_form_token']
    response=client.post(path,data={**payload,'auth_form_token':token})
    try:
        assert response.status_code==(302 if path=='/login' else 200),'Unexpected account status'
        if path=='/register':assert b'Registration Successful' in response.data
    finally:response.close()


def analytic_bench(rec):
    from performance import summarize_session,historical_performance
    for count in (1,10,100):
        # Input fixture construction deliberately precedes phase peak reset.
        inputs=[]
        for s in range(count):
            training=dict(session_id=s,completed_at=datetime(2026,1,1,tzinfo=timezone.utc),scenario_ids=list(range(10)))
            responses=[dict(response_id=s*10+i,session_id=s,scenario_id=i,user_answer=i%2,
                is_correct=int(i%3!=0),response_time=12+i,confidence_level=4,
                difficulty_at_response='intermediate',reasoning=str(s*10+i)+'x'*400,
                phishing_technique=None,learning_objectives=None) for i in range(10)]
            inputs.append((training,responses))
        gc.collect()
        with rec.phase('isolated_analytics_'+str(count)+'_sessions'):
            summaries=[summarize_session(t,r) for t,r in inputs]
            result=historical_performance(summaries)
            assert result['completed_count']==count
        del inputs,summaries,result,training,responses
        gc.collect()
        rec.mark('analytics_'+str(count)+'_released')


def lifecycle(rec,args,metadata):
    with rec.phase('application_import_and_configuration'):
        from dotenv import load_dotenv
        load_dotenv(HARNESS_ROOT/'.env')
        import database
        from validation_support import require_test_target,supabase_project
        from psycopg.conninfo import conninfo_to_dict
        from psycopg import sql
        import psycopg
        os.environ['PHISHSENSE_SECRET_KEY']=secrets.token_hex(32)
        import app as application
    with rec.phase('startup_snapshot_instrumentation'):
        rec.snapshot('startup')
    analytic_bench(rec)
    test=require_test_target()  # compare original production identity before env substitution
    reference=supabase_project(test);target=conninfo_to_dict(test)
    original_connect=psycopg.connect
    def guarded(conninfo='',**kwargs):
        if supabase_project(conninfo)!=reference:raise ValueError('Non-test connection blocked')
        p=conninfo_to_dict(conninfo)
        if any(p.get(k,'5432' if k=='port' else '')!=target.get(k,'5432' if k=='port' else '') for k in ('host','user','dbname','port')):raise ValueError('Test routing mismatch')
        if any(k in kwargs for k in ('host','hostaddr','user','dbname','port','service')):raise ValueError('Routing override blocked')
        return original_connect(conninfo,**kwargs)
    namespace='phishsense_review_'+uuid.uuid4().hex
    metadata.update(production_access='blocked; no production connection',owned_schema=namespace,schema_created=False,schema_removed=False)
    from unittest.mock import patch
    with patch.object(psycopg,'connect',guarded),patch.dict(os.environ,{'DATABASE_URL':test}):
        with database.get_db_connection() as owner:
            owner.execute('SET TRANSACTION READ ONLY');assert owner.pgconn.ssl_in_use
            owner.commit()
            with rec.phase('disposable_schema_creation'):
                owner.execute(sql.SQL('CREATE SCHEMA {}').format(sql.Identifier(namespace)));owner.commit()
                metadata['schema_created']=True
            def connect():
                c=database.get_db_connection()
                try:c.execute(sql.SQL('SET search_path TO {}').format(sql.Identifier(namespace)));return c
                except Exception:c.close();raise
            try:
                with connect() as c:
                    c.execute((ROOT/'schema.sql').read_text())
                    from scenario_review import seed_review
                    allowed=('sender_name','sender_email','subject','email_body','is_phishing','difficulty_level','explanation','phishing_intent','phishing_technique','target_category','source_id','training_context','learning_objectives','matched_pair_id','introduced_in_version')
                    base=[json.loads(line) for line in (ROOT/'data/scenarios_approved_for_prototype.jsonl').read_text().splitlines()]
                    originals=[dict(scenario_id=101+i,**{k:s.get(k) for k in allowed}) for i,s in enumerate(base)]
                    assert seed_review(c,originals)==27
                    truth={r['scenario_id']:r['is_phishing'] for r in c.execute('SELECT scenario_id,is_phishing FROM training_scenarios')}
                app=application.app;app.config.update(TESTING=True,SESSION_COOKIE_NAME='memory_profile_only')
                with patch.object(application,'get_db_connection',connect):
                    clients=[]
                    for group in ('experimental','control'):
                        client=app.test_client();password=secrets.token_urlsafe(24)
                        account=dict(username='memory_'+group,email='memory_'+group+'@example.invalid',password=password)
                        with rec.phase(group+'_registration'):account_post(client,'/register',account)
                        with connect() as c:c.execute('UPDATE users SET study_group=%s WHERE username=%s',(group,account['username']))
                        with rec.phase(group+'_authentication'):account_post(client,'/login',account)
                        del password,account
                        with rec.phase(group+'_dashboard_empty'):get_page(client,'/dashboard')
                        with rec.phase(group+'_scenario_selection'):get_page(client,'/inbox')
                        with client.session_transaction() as state:sid=state['training_session_id']
                        for position in range(10):
                            with connect() as c:ids=c.execute('SELECT scenario_ids FROM training_sessions WHERE session_id=%s',(sid,)).fetchone()['scenario_ids']
                            item=ids[position]
                            with client.session_transaction() as state:
                                from participant_refs import item_reference
                                ref=item_reference(app.secret_key,state['user_id'],sid,item,state['training_nonce'])
                            with rec.phase(group+'_training_'+str(position+1)):
                                get_page(client,'/training',query_string={'item_ref':ref})
                                with client.session_transaction() as state:token=state['active_form_token']
                                response=client.post('/training',data=dict(item_ref=ref,form_token=token,user_answer=truth[item] if group=='experimental' else 1-truth[item],confidence_level=4,reasoning='Synthetic profiling reasoning; no participant data.'))
                                try:assert response.status_code==200
                                finally:response.close()
                            if position==4:
                                with connect() as c:
                                    result=c.execute('SELECT applied_difficulty FROM difficulty_evaluations WHERE session_id=%s AND block_number=1',(sid,)).fetchone()
                                    assert result and result['applied_difficulty']==('advanced' if group=='experimental' else 'beginner')
                        with connect() as c:
                            saved=c.execute('SELECT * FROM training_sessions WHERE session_id=%s',(sid,)).fetchone()
                            assert saved['completed_at'] is not None and len(saved['scenario_ids'])==10
                            assert sum(truth[i] for i in saved['scenario_ids'])==5
                            assert c.execute('SELECT count(*) AS n FROM training_responses WHERE session_id=%s',(sid,)).fetchone()['n']==10
                        with rec.phase(group+'_results'):get_page(client,'/results',query_string={'session_id':sid})
                        with rec.phase(group+'_dashboard_completed'):get_page(client,'/dashboard')
                        clients.append(client)
                    if args.history_sessions:
                        with rec.phase('synthetic_history_fixture_setup'):
                            from adaptive import balanced_session_scenarios, VERSION
                            from psycopg.types.json import Jsonb
                            with clients[0].session_transaction() as state:uid=state['user_id']
                            with connect() as c:
                                plan=balanced_session_scenarios(c,uid,'experimental')
                                generated=[r['session_id'] for r in c.execute('''
                                    INSERT INTO training_sessions(user_id,session_type,current_difficulty,
                                        study_group,algorithm_version,scenario_ids,completed_at)
                                    SELECT %s,'training','intermediate','experimental',%s,%s,
                                        CURRENT_TIMESTAMP - INTERVAL '1 day'
                                    FROM generate_series(1,%s) RETURNING session_id
                                ''',(uid,VERSION,Jsonb(plan),args.history_sessions))]
                                written=c.execute('''INSERT INTO training_responses(session_id,scenario_id,
                                    user_answer,is_correct,reasoning,confidence_level,response_time,difficulty_at_response)
                                    SELECT ts.session_id,s.scenario_id,
                                        CASE WHEN item.ord%%4=0 THEN 1-s.is_phishing ELSE s.is_phishing END,
                                        CASE WHEN item.ord%%4=0 THEN 0 ELSE 1 END,
                                        'Synthetic memory fixture ' || ts.session_id || ':' || item.ord || repeat('x',400),
                                        3,10+item.ord,s.difficulty_level
                                    FROM training_sessions ts
                                    CROSS JOIN LATERAL jsonb_array_elements_text(ts.scenario_ids)
                                        WITH ORDINALITY AS item(value,ord)
                                    JOIN training_scenarios s ON s.scenario_id=item.value::int
                                    WHERE ts.session_id=ANY(%s)
                                ''',(generated,))
                                assert written.rowcount==args.history_sessions*10
                            del generated,plan
                        for n in range(3):
                            gc.collect()
                            with rec.phase('scaled_dashboard_'+str(n+1)):
                                get_page(clients[0],'/dashboard')
                    gc.collect();rec.mark('warm_after_two_completed_sessions')
                    with rec.phase('warm_snapshot_instrumentation'):
                        rec.snapshot('warm')
                    rec.mark('warm_after_snapshot_before_reads')
                    for repeat in range(args.read_repeats):
                        with rec.phase('fixed_data_read_cycle_'+str(repeat+1)):
                            for client in clients:
                                for path in ('/dashboard','/history','/results'):get_page(client,path)
                        gc.collect();rec.mark('read_cycle_'+str(repeat+1)+'_after_gc')
                    with connect() as c:
                        assert c.execute('SELECT count(*) AS n FROM training_responses').fetchone()['n']==20+args.history_sessions*10
                    metadata.update(completed_sessions=2+args.history_sessions,recorded_responses=20+args.history_sessions*10,generated_history_sessions=args.history_sessions,read_cycles=args.read_repeats,corpus='27 local refined fictional scenarios; isolated review copy')
                    for i,client in enumerate(clients):
                        with rec.phase(('experimental' if i==0 else 'control')+'_logout'):
                            get_page(client,'/logout')
                            with client.session_transaction() as state:token=state['auth_form_token']
                            response=client.post('/logout',data={'auth_form_token':token})
                            try:assert response.status_code==302
                            finally:response.close()
                    clients.clear();del client
            finally:
                if metadata['schema_created']:
                    with rec.phase('own_schema_cleanup'):
                        owner.execute(sql.SQL('DROP SCHEMA {} CASCADE').format(sql.Identifier(namespace)));owner.commit()
                        assert owner.execute('SELECT count(*) AS n FROM information_schema.schemata WHERE schema_name=%s',(namespace,)).fetchone()['n']==0
                        metadata['schema_removed']=True


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--read-repeats',type=int,default=5)
    parser.add_argument('--application-root',type=Path,default=HARNESS_ROOT,help='Optional read-only baseline source snapshot')
    parser.add_argument('--source-label',default='working-tree')
    parser.add_argument('--history-sessions',type=int,default=0,help='Additional synthetic completed history sessions')
    args=parser.parse_args()
    assert 1<=args.read_repeats<=30
    assert 0<=args.history_sessions<=1000
    global ROOT
    ROOT=args.application_root.expanduser().resolve()
    assert (ROOT/'app.py').is_file() and (ROOT/'performance.py').is_file()
    sys.path.insert(0,str(ROOT))
    assert tracemalloc.is_tracing(),'Start Python with -X tracemalloc=5'
    args.output=args.output.expanduser().resolve();args.output.mkdir(parents=True,exist_ok=False)
    rec=Recorder(args.output)
    metadata=dict(source_label=args.source_label,history_sessions_requested=args.history_sessions,application_sha256={f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in ('app.py','performance.py','templates/dashboard.html')},profile_started_utc=datetime.now(timezone.utc).isoformat(),profiler_script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),version=(ROOT/'VERSION').read_text().strip(),python=platform.python_version(),platform=platform.system()+' '+platform.machine(),profiler='tracemalloc',trace_frames=tracemalloc.get_traceback_limit(),sampling_seconds=.1,status='incomplete',source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=HARNESS_ROOT).decode().strip())
    code=0
    try:
        lifecycle(rec,args,metadata);metadata['status']='completed'
    except Exception as error:
        metadata['status']='failed';metadata['error_type']=type(error).__name__
        metadata['error_categories']=[x for x in ('connection refused','timeout expired','certificate verify failed','password authentication failed') if x in str(error).lower()]
        print('Profiling stopped without retry:',metadata['error_type'],metadata['error_categories'],flush=True);code=1
    finally:
        rec.finish(metadata)
        print('Aggregate profiling evidence saved:',args.output,flush=True)
    return code

if __name__=='__main__':raise SystemExit(main())
