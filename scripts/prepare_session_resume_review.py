"""Prepare one two-response session per new synthetic TEST account for resume review.

No historical edits, direct response inserts, production fallback or retries.
The existing private state/account files must come from the guarded TEST CLI.
"""
import argparse
import json
import os
from pathlib import Path
import secrets
import sys
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT),str(ROOT/'tests')]
import database
import psycopg
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict
from validation_support import require_test_target,supabase_project
from scripts.manage_participants import read_review_state,verify_schema_ownership
from scripts.prepare_ui_phase4_review import private_values
from test_database import account_form
from item_helpers import open_item,submit_item
import test_diagnostics as diagnostics


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state',type=Path,required=True)
    parser.add_argument('--group',choices=('experimental','control'),required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();target=require_test_target();expected=conninfo_to_dict(target);identity=supabase_project(target)
    path,state=read_review_state(args.state,identity)
    args.output.mkdir(mode=0o700,parents=True,exist_ok=False)
    recorder=diagnostics.Recorder(args.output/'diagnostics');native=psycopg.connect
    report=dict(status='incomplete',schema_intentionally_retained=True,group=args.group)
    def guarded(conninfo='',**kwargs):
        p=conninfo_to_dict(conninfo)
        if supabase_project(conninfo)!=identity or any(p.get(k,'5432' if k=='port' else '')!=expected.get(k,'5432' if k=='port' else '') for k in ('host','user','dbname','port')):raise ValueError('Non-TEST route blocked')
        if any(k in kwargs for k in ('host','hostaddr','user','dbname','port','service')):raise ValueError('Routing override blocked')
        return recorder.connect(native,conninfo,**kwargs)
    prior_recorder=diagnostics.CURRENT
    try:
        accounts=[private_values(p) for p in path.parent.glob('P-*.txt')]
        selected=[r for r in accounts if r['Group']==args.group]
        if len(selected)!=1:raise ValueError('Exactly one fresh account per group required')
        account=selected[0];diagnostics.CURRENT=recorder
        with patch.object(psycopg,'connect',guarded),patch.dict(os.environ,{'DATABASE_URL':target}):
            with database.get_db_connection() as owner:
                if not owner.pgconn.ssl_in_use:raise ValueError('Verified TLS required')
                verify_schema_ownership(owner,state);owner.execute(sql.SQL('SET search_path TO {}').format(sql.Identifier(state['schema'])))
                uid=owner.execute('SELECT user_id FROM users WHERE email=%s AND study_group=%s',(account['Login email'],args.group)).fetchone()['user_id']
                if owner.execute('SELECT count(*) AS n FROM training_sessions WHERE user_id=%s',(uid,)).fetchone()['n']:raise ValueError('Existing history must not be seeded or changed')
                truth={r['scenario_id']:r['is_phishing'] for r in owner.execute('SELECT scenario_id,is_phishing FROM training_scenarios')};owner.commit()
                import app as application
                application.app.secret_key=secrets.token_hex(32);application.app.config['TESTING']=True;application.app.logger.disabled=True
                factory=lambda:diagnostics.scoped_connection(database.get_db_connection,state['schema'])
                with patch.object(application,'get_db_connection',factory):
                    client=application.app.test_client()
                    def login():
                        assert account_form(client,'/login',dict(email=account['Login email'],password=account['Password'])).status_code==302
                    login();assert client.get('/inbox').status_code==200
                    with client.session_transaction() as cookie:sid=cookie['training_session_id']
                    plan=owner.execute('SELECT scenario_ids FROM training_sessions WHERE session_id=%s',(sid,)).fetchone()['scenario_ids'];owner.commit()
                    for position in range(2):
                        assert open_item(client,plan[position]).status_code==200
                        with client.session_transaction() as cookie:token=cookie['active_form_token']
                        answer=truth[plan[position]] if position==0 else 1-truth[plan[position]]
                        assert submit_item(client,dict(scenario_id=plan[position],form_token=token,user_answer=answer,confidence_level=4,reasoning='Synthetic resume review: sender, destination and workplace context examined.')).status_code==200
                    def snapshot():
                        rows={t:owner.execute('SELECT * FROM '+t+' WHERE session_id=%s ORDER BY 1',(sid,)).fetchall() for t in ('training_sessions','training_responses','difficulty_evaluations','gamification_sessions','gamification_responses')}
                        owner.commit();return rows
                    before=snapshot()
                    assert len(before['training_responses'])==2 and before['training_sessions'][0]['completed_at'] is None
                    assert account_form(client,'/logout').status_code==302
                    login();assert client.get('/training',follow_redirects=True).status_code==200
                    with client.session_transaction() as cookie:assert cookie['training_session_id']==sid
                    assert snapshot()==before
                    assert owner.execute('SELECT count(*) AS n FROM training_sessions WHERE user_id=%s',(uid,)).fetchone()['n']==1
                    import gamification
                    game=gamification.session_summary(owner,uid,sid);owner.commit()
                    assert game['points']==100
                    report.update(status='passed',session_id=sid,recorded_responses=2,points=game['points'],budget=game['budget_remaining'],logout_login_resume_preserved=True)
    except Exception as error:
        report['failure']=diagnostics.safe(error);print('Resume review preparation stopped:',diagnostics.safe(error))
    finally:
        diagnostics.CURRENT=prior_recorder;recorder.save();(args.output/'report.json').write_text(json.dumps(report,indent=2))
    print('Resume review preparation:',report['status'],'connections:',recorder.successes,'failures:',recorder.failures,'active:',recorder.active)
    return 0 if report['status']=='passed' else 1


if __name__=='__main__':
    try:raise SystemExit(main())
    except Exception as error:
        print('Preparation stopped without retry:',diagnostics.safe(error));raise SystemExit(1)
