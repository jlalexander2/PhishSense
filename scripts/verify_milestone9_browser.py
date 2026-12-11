"""T52/T55: owned TEST-only browser verification with private evidence/cleanup.

Requires optional Playwright in --browser-python and installed Chrome. No public
review/admin routes, production source queries, plaintext credential logs or retries.
"""
import argparse
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import time
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import database
import psycopg
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict
from validation_support import require_test_target,supabase_project
from scripts.manage_participants import read_review_state,verify_schema_ownership
from test_diagnostics import Recorder,safe


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser-python',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--port',type=int,default=5012)
    parser.add_argument('--axe-script',type=Path)
    parser.add_argument('--registration-check',action='store_true')
    parser.add_argument('--resume-check',action='store_true')
    args=parser.parse_args()
    if not 1024<=args.port<=65535:raise ValueError('Unprivileged loopback port required')
    with socket.socket() as probe:probe.bind(('127.0.0.1',args.port))
    original_env=dict(os.environ)
    args.output.mkdir(mode=0o700,parents=True,exist_ok=False);args.output.chmod(0o700)
    recorder=Recorder(args.output/'diagnostics')
    report=dict(status='incomplete',cleanup='unverified',production_access='blocked',checks=[])
    server=None;owner=None;state_path=None
    target=require_test_target();expected=conninfo_to_dict(target);identity=supabase_project(target)
    native=psycopg.connect
    def guarded(conninfo='',**kwargs):
        params=conninfo_to_dict(conninfo)
        if supabase_project(conninfo)!=identity or any(params.get(k,'5432' if k=='port' else '')!=expected.get(k,'5432' if k=='port' else '') for k in ('host','user','dbname','port')):
            raise ValueError('Non-test connection blocked')
        if any(k in kwargs for k in ('host','hostaddr','user','dbname','port','service')):raise ValueError('Routing override blocked')
        return recorder.connect(native,conninfo,**kwargs)
    def cli(*arguments):
        result=subprocess.run([sys.executable,str(ROOT/'scripts/manage_participants.py'),*arguments],cwd=ROOT,env=original_env,capture_output=True,text=True)
        if result.returncode:raise RuntimeError('TEST CLI did not complete; private state must be preserved')
        return result.stdout.strip()
    try:
        subprocess.run([str(args.browser_python),'-c','import playwright.sync_api'],check=True,capture_output=True)
        prepared=cli('prepare')
        state_path=Path(prepared.split('Private state: ',1)[1])
        state_path,state=read_review_state(state_path,identity)
        report['private_state_file']=str(state_path)
        for group in ('experimental','control'):cli('enroll','--state',str(state_path),'--group',group)
        with patch.object(psycopg,'connect',guarded),patch.dict(os.environ,{'DATABASE_URL':target}):
            try:
                recorder.phase='fixture'
                owner=database.get_db_connection()
                if not owner.pgconn.ssl_in_use:raise ValueError('Verified TLS required')
                owner.execute('SET TRANSACTION READ ONLY');verify_schema_ownership(owner,state)
                owner.execute(sql.SQL('SET search_path TO {}').format(sql.Identifier(state['schema'])))
                rows=owner.execute('SELECT * FROM training_scenarios ORDER BY scenario_id').fetchall()
                assert len(rows)==27
                accounts={}
                for f in state_path.parent.glob('P-*.txt'):
                    values=dict(x.split(': ',1) for x in f.read_text().splitlines() if ': ' in x)
                    accounts[values['Group']]=str(f)
                assert set(accounts)=={'experimental','control'}
                # Render only the current local TEST corpus; no database fallback.
                import app as application
                from email_presentation import present_email
                from flask import render_template
                def forbidden():raise AssertionError('Static fixture rendering must not connect to a database')
                fixtures=[];screens=[];seen=set()
                with patch.object(application,'get_db_connection',forbidden):
                    for row in rows:
                        if not any(p['kind']=='attachment' for p in present_email(row)['parts']):continue
                        with application.app.test_request_context('/'):
                            response=application.app.make_response(render_template('training.html',scenario=row,username='Synthetic inspection fixture',form_token='fixture-only',item_ref='fixture-only'))
                            response=application.app.process_response(response)
                        if row['is_phishing'] not in seen:screens.append(len(fixtures));seen.add(row['is_phishing'])
                        fixtures.append(dict(html=response.get_data(as_text=True),attachments=True))
                    hostile=dict(subject='Synthetic hostile fixture',sender_name='Fictional sender',sender_email='sender@example.invalid',email_body='[[attachment:<img src=x>.pdf|<script>document.body.dataset.unsafe="yes"</script><iframe src=x>]]')
                    with application.app.test_request_context('/'):
                        html=render_template('training.html',scenario=hostile,username='Synthetic inspection fixture',form_token='fixture-only',item_ref='fixture-only')
                    fixtures.append(dict(html=html,attachments=True))
                scenarios={r['subject']:dict(truth=r['is_phishing'],source_id=r['source_id']) for r in rows}
                assert len(scenarios)==27
                fixture=dict(accounts=accounts,scenarios=scenarios,rendered_cases=fixtures,screenshot_cases=screens,csp=response.headers['Content-Security-Policy'])
                fixture_path=args.output/'private_browser_fixture.json'
                fd=os.open(str(fixture_path),os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
                with os.fdopen(fd,'w') as f:json.dump(fixture,f)
                owner.commit()  # Held owner is idle while the real browser uses other connections.
                server=subprocess.Popen([sys.executable,str(ROOT/'scripts/manage_participants.py'),'serve','--state',str(state_path),'--port',str(args.port)],cwd=ROOT,env=original_env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
                for _ in range(100):
                    if server.poll() is not None:raise RuntimeError('TEST review server startup failed')
                    with socket.socket() as probe:
                        probe.settimeout(.2)
                        if probe.connect_ex(('127.0.0.1',args.port))==0:break
                    time.sleep(.1)  # HTTP server readiness only, never a database retry.
                else:raise RuntimeError('TEST review server did not become ready')
                recorder.phase='browser'
                worker_args=[str(args.browser_python),str(ROOT/'scripts/milestone9_browser_worker.py'),'--fixture',str(fixture_path),'--output',str(args.output/'browser'),'--port',str(args.port)]
                if args.axe_script is not None:worker_args.extend(['--axe-script',str(args.axe_script)])
                if args.registration_check:worker_args.append('--registration-check')
                if args.resume_check:worker_args.append('--resume-check')
                worker=subprocess.run(worker_args,cwd=ROOT,env=original_env)
                if worker.returncode:raise RuntimeError('Browser assertions failed; inspect private browser report')
                recorder.phase='database_verification'
                owner.execute('SET TRANSACTION READ ONLY')
                verify_schema_ownership(owner,state)
                from adaptive import CONTROL_SCHEDULE,pair_safe,balanced_plan_safe
                from performance import session_results,dashboard_summary,learner_history
                import gamification
                for group in ('experimental','control'):
                    training=owner.execute('SELECT * FROM training_sessions WHERE study_group=%s',(group,)).fetchone()
                    assert training and training['completed_at'] is not None and training['participant_id'] is not None
                    assert pair_safe(owner,training['scenario_ids']) and balanced_plan_safe(owner,training['scenario_ids'])
                    result=session_results(owner,training['user_id'],training['session_id'])
                    assert result['response_count']==10 and result['accuracy_percent']==(100 if group=='experimental' else 0)
                    if args.resume_check:
                        assert owner.execute('SELECT count(*) AS n FROM training_sessions WHERE user_id=%s',(training['user_id'],)).fetchone()['n']==1
                    assert result['average_confidence']==4 and all(r['confidence_level']==4 and r['response_time']>=0 and r['reasoning']=='Synthetic Milestone 9 browser reasoning.' for r in result['responses'])
                    expected_levels=('intermediate',)*5+('advanced',)*5 if group=='experimental' else CONTROL_SCHEDULE
                    assert tuple(r['difficulty_at_response'] for r in result['responses'])==expected_levels
                    projected=dashboard_summary(owner,training['user_id']);historical=learner_history(owner,training['user_id'])
                    assert set(projected['overall'])=={'response_count','correct_count','accuracy_percent','average_response_time','average_confidence'}
                    assert all(projected['overall'][k]==historical['overall'][k] for k in projected['overall'])
                    assert projected['completed_count']==historical['completed_count']
                    game=gamification.session_summary(owner,training['user_id'],training['session_id'])
                    assert game['points']==(1250 if group=='experimental' else 250)
                    assert game['budget_remaining']==(100000 if group=='experimental' else 37500)
                    report['checks'].append(group+': identity, ten responses, correct difficulty/order/balance/pairs, stored reasoning/confidence/time, metrics equivalence and rewards verified')
                if args.registration_check:
                    public=owner.execute("SELECT u.study_group,rp.participant_id FROM users u LEFT JOIN research_participants rp USING(user_id) WHERE u.username LIKE 'UIReview-%'").fetchall()
                    assert len(public)==1 and public[0]['study_group']=='unassigned' and public[0]['participant_id'] is None
                    assert owner.execute('SELECT count(*) AS n FROM research_participants').fetchone()['n']==2
                    report['checks'].append('Public registration remains unassigned and does not enroll a research participant; existing two research enrollments preserved.')
                owner.commit();report['status']='passed'
            finally:
                if server:
                    server.send_signal(signal.SIGINT)
                    try:server.wait(timeout=15)
                    except subprocess.TimeoutExpired:raise RuntimeError('Review server did not stop; preserve private state')
                if owner is not None:
                    recorder.phase='cleanup'
                    try:
                        owner.rollback();verify_schema_ownership(owner,state)
                        owner.execute(sql.SQL('DROP SCHEMA {} CASCADE').format(sql.Identifier(state['schema'])))
                        owner.commit()
                        assert not owner.execute('SELECT 1 FROM pg_namespace WHERE nspname=%s',(state['schema'],)).fetchone()
                        owner.commit();report['cleanup']='confirmed'
                        (state_path.parent/'cleanup.txt').write_text('Owned M9 TEST browser schema removed. No other schema changed.\n')
                    except Exception as error:report['cleanup_error']=safe(error)
                    finally:owner.close()
    except Exception as error:
        report['failure']=safe(error)
        print('M9 browser verification stopped:',safe(error),flush=True)
    finally:
        recorder.save();(args.output/'verification_report.json').write_text(json.dumps(report,indent=2))
        print('M9 browser status:',report['status'],'cleanup:',report['cleanup'],'private evidence:',args.output,flush=True)
    return 0 if report['status']=='passed' and report['cleanup']=='confirmed' else 1


if __name__=='__main__':raise SystemExit(main())
