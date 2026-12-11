"""Seed only an empty learner in an owned disposable review schema via real routes.

Two synthetic sessions per condition; no direct response/result/reward inserts,
production fallback, credential output, retry, or modification of existing sessions.
Run each condition separately to bound database connection bursts.
"""
import argparse
import json
import logging
import os
from pathlib import Path
import secrets
import sys
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'tests')]
import database
import psycopg
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict
from validation_support import require_test_target,supabase_project
from scripts.manage_participants import read_review_state,verify_schema_ownership
import test_diagnostics as diagnostics
from item_helpers import open_item,submit_item
from test_database import account_form


def private_values(file):
    fd=os.open(str(file),os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd) as f:
        import stat
        s=os.fstat(f.fileno())
        if not stat.S_ISREG(s.st_mode) or s.st_uid!=os.getuid() or s.st_mode&0o077 or s.st_size>8192:
            raise ValueError('Private bounded credential file required')
        return dict(x.split(': ',1) for x in f.read().splitlines() if ': ' in x)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state',type=Path,required=True)
    parser.add_argument('--group',choices=('experimental','control'),required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    target=require_test_target();identity=supabase_project(target);expected=conninfo_to_dict(target)
    path,state=read_review_state(args.state,identity)
    args.output.mkdir(mode=0o700,parents=True,exist_ok=False)
    recorder=diagnostics.Recorder(args.output/'diagnostics');native=psycopg.connect
    report=dict(status='incomplete',schema_intentionally_retained=True,group=args.group,sessions=[])
    def guarded(conninfo='',**kwargs):
        params=conninfo_to_dict(conninfo)
        if supabase_project(conninfo)!=identity or any(params.get(k,'5432' if k=='port' else '')!=expected.get(k,'5432' if k=='port' else '') for k in ('host','user','dbname','port')):
            raise ValueError('Non-TEST routing blocked')
        if any(k in kwargs for k in ('host','hostaddr','user','dbname','port','service')):raise ValueError('Override blocked')
        return recorder.connect(native,conninfo,**kwargs)
    try:
        values=[private_values(p) for p in path.parent.glob('P-*.txt')]
        selected=[v for v in values if v['Group']==args.group]
        if len(selected)!=1:raise ValueError('One new synthetic account per condition required')
        credential=selected[0]
        diagnostics.CURRENT=recorder
        with patch.object(psycopg,'connect',guarded),patch.dict(os.environ,{'DATABASE_URL':target}):
            with database.get_db_connection() as owner:
                if not owner.pgconn.ssl_in_use:raise ValueError('Verified TLS required')
                owner.execute('SET TRANSACTION READ ONLY');verify_schema_ownership(owner,state)
                owner.execute(sql.SQL('SET search_path TO {}').format(sql.Identifier(state['schema'])))
                users=owner.execute('SELECT user_id,study_group FROM users WHERE email=%s',(credential['Login email'],)).fetchall()
                if len(users)!=1 or users[0]['study_group']!=args.group:raise ValueError('Synthetic enrollment mismatch')
                uid=users[0]['user_id']
                if owner.execute('SELECT count(*) AS n FROM training_sessions WHERE user_id=%s',(uid,)).fetchone()['n']:
                    raise ValueError('Refusing to seed a learner with existing history')
                truths={r['scenario_id']:r['is_phishing'] for r in owner.execute('SELECT scenario_id,is_phishing FROM training_scenarios')}
                if len(truths)!=27:raise ValueError('Expected complete review corpus')
                owner.commit()
                import app as application
                application.app.secret_key=secrets.token_hex(32);application.app.config['TESTING']=True
                application.app.logger.disabled=True;logging.getLogger('werkzeug').setLevel(logging.CRITICAL)
                factory=lambda:diagnostics.scoped_connection(database.get_db_connection,state['schema'])
                with patch.object(application,'get_db_connection',factory):
                    client=application.app.test_client()
                    assert account_form(client,'/login',dict(email=credential['Login email'],password=credential['Password'])).status_code==302
                    assert client.get('/dashboard').status_code==200
                    for ordinal in range(2):
                        recorder.phase='synthetic_session_'+str(ordinal+1)
                        with client.session_transaction() as cookie:token=cookie['start_training_token']
                        assert client.post('/training/start',data={'form_token':token}).status_code==302
                        assert client.get('/inbox').status_code==200
                        with client.session_transaction() as cookie:sid=cookie['training_session_id']
                        missed=alarms=0
                        for position in range(10):
                            plan=owner.execute('SELECT scenario_ids FROM training_sessions WHERE session_id=%s AND user_id=%s',(sid,uid)).fetchone()['scenario_ids'];owner.commit()
                            scenario_id=plan[position];truth=truths[scenario_id]
                            assert open_item(client,scenario_id).status_code==200
                            with client.session_transaction() as cookie:form_token=cookie['active_form_token']
                            correct=True
                            if args.group=='control':correct=ordinal==1
                            elif ordinal==1:
                                if truth and missed<1:correct=False;missed+=1
                                elif not truth and alarms<2:correct=False;alarms+=1
                            response=submit_item(client,dict(scenario_id=scenario_id,user_answer=truth if correct else 1-truth,reasoning='Synthetic visual-review response: evaluated sender, destination and workplace context.',confidence_level=4 if ordinal==0 else 3,form_token=form_token))
                            assert response.status_code==200
                        from performance import session_results
                        from adaptive import CONTROL_SCHEDULE,pair_safe,balanced_plan_safe
                        result=session_results(owner,uid,sid)
                        assert result['is_complete'] and result['response_count']==10
                        expected_accuracy=(100 if ordinal==0 else 70) if args.group=='experimental' else (0 if ordinal==0 else 100)
                        assert result['accuracy_percent']==expected_accuracy
                        row=owner.execute('SELECT scenario_ids FROM training_sessions WHERE session_id=%s',(sid,)).fetchone()
                        assert pair_safe(owner,row['scenario_ids']) and balanced_plan_safe(owner,row['scenario_ids'])
                        if args.group=='control':assert tuple(r['difficulty_at_response'] for r in result['responses'])==CONTROL_SCHEDULE
                        report['sessions'].append(dict(session_id=sid,response_count=10,accuracy_percent=result['accuracy_percent']))
                        owner.commit()
                        assert client.get('/results?session_id='+str(sid)).status_code==200
                        assert client.get('/history').status_code==200
                    if args.group=='experimental':
                        from mistakes import learner_mistakes
                        summary=learner_mistakes(owner,uid);assert [e['count'] for e in summary['errors']]==[1,2]
                        assert [e['recurring'] for e in summary['errors']]==[False,True]
                        owner.commit()
                    assert client.get('/mistakes').status_code==200
                    report['status']='passed'
    except Exception as error:
        report['failure']=diagnostics.safe(error)
        print('Synthetic review preparation stopped without retry:',diagnostics.safe(error),flush=True)
    finally:
        diagnostics.CURRENT=None;recorder.save()
        (args.output/'report.json').write_text(json.dumps(report,indent=2))
    print('Synthetic review preparation:',report['status'],'successful connections:',recorder.successes,'failures:',recorder.failures,'active:',recorder.active,flush=True)
    return 0 if report['status']=='passed' else 1


if __name__=='__main__':
    try:raise SystemExit(main())
    except Exception as error:
        print('Review preparation stopped without retry:',diagnostics.safe(error))
        raise SystemExit(1)
