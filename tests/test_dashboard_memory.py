"""Dashboard projection must equal existing history semantics without full rows."""
from datetime import datetime, timezone

import pytest
from performance import dashboard_summary, learner_history
from test_database import postgres
from test_adaptive import seed
from test_performance import populate, answer


def compare(conn,user):
    old=learner_history(conn,user);new=dashboard_summary(conn,user)
    assert new['completed_count']==old['completed_count']
    assert new['in_progress_count']==len(old['in_progress'])
    expected=old['completed_sessions'][-1]['session_id'] if old['completed_sessions'] else None
    assert (new['latest']['session_id'] if new['latest'] else None)==expected
    assert new['accuracy_change_points']==old['accuracy_change_points']
    for key in ('response_count','correct_count','accuracy_percent','average_response_time','average_confidence'):
        # Exact equality: use statistics.mean for response_time in both paths.
        assert new['overall'][key]==old['overall'][key]
    return new


def test_dashboard_summary_empty_legacy_partial_foreign_and_tied_sessions(postgres):
    with postgres() as c:
        seed(c)
        user=c.execute("INSERT INTO users(username,email,password_hash) VALUES ('summary','summary@example.invalid','hash') RETURNING user_id").fetchone()['user_id']
        other=c.execute("INSERT INTO users(username,email,password_hash) VALUES ('other-summary','other-summary@example.invalid','hash') RETURNING user_id").fetchone()['user_id']
        compare(c,user)
        assessment,ids=populate(c,user,True)
        c.execute("UPDATE training_sessions SET session_type='pre_test' WHERE session_id=%s",(assessment,))
        for i in ids:answer(c,assessment,i,0)
        empty_initial,_=populate(c,user,True)
        compare(c,user)  # Completed but no recorded response: all averages remain None.
        first,ids=populate(c,user,True)
        for i in ids:answer(c,first,i)
        second,ids=populate(c,user,True)
        for i in ids[:3]:answer(c,second,i,0)
        partial,ids=populate(c,user)
        for i in ids:answer(c,partial,i,0)  # A full legacy unmarked session remains excluded.
        foreign,ids=populate(c,other,True)
        for i in ids:answer(c,foreign,i,0)
        stamp=datetime(2026,1,1,tzinfo=timezone.utc)
        c.execute('UPDATE training_sessions SET completed_at=%s WHERE completed_at IS NOT NULL',(stamp,))
        compare(c,user)
        # Completed zero-response session remains latest, but does not enter change calculation.
        empty,_=populate(c,user,True)
        c.execute('UPDATE training_sessions SET completed_at=%s WHERE session_id=%s',(stamp,empty))
        # Assessment records must never enter training summaries.
        c.execute("UPDATE training_sessions SET session_type='post_test' WHERE session_id=%s",(foreign,))
        c.execute('UPDATE training_responses SET response_time=response_id*0.0000000123456789 WHERE session_id=%s',(first,))
        tables=('users','training_sessions','training_responses','difficulty_evaluations','training_scenarios')
        before={t:c.execute('SELECT * FROM '+t+' ORDER BY 1').fetchall() for t in tables}
        result=compare(c,user)
        assert result['latest']['session_id']==empty and result['overall']['response_count']==13
        assert before=={t:c.execute('SELECT * FROM '+t+' ORDER BY 1').fetchall() for t in tables}
        # More than two cursor batches, with long reasoning that the dashboard
        # must not retrieve. Synthetic legacy fixtures only.
        from psycopg.types.json import Jsonb
        bulk=[r['session_id'] for r in c.execute("""
            INSERT INTO training_sessions(user_id,session_type,scenario_ids,completed_at)
            SELECT %s,'training',%s,CURRENT_TIMESTAMP FROM generate_series(1,30)
            RETURNING session_id
        """,(user,Jsonb(ids)))]
        c.execute("""INSERT INTO training_responses(session_id,scenario_id,user_answer,
                is_correct,reasoning,confidence_level,response_time,difficulty_at_response)
            SELECT ts.session_id,s.scenario_id,s.is_phishing,1,repeat('x',5000),4,
                row_number() OVER (ORDER BY ts.session_id,s.scenario_id)::float/13,
                s.difficulty_level
            FROM training_sessions ts CROSS JOIN training_scenarios s
            WHERE ts.session_id=ANY(%s) AND s.scenario_id=ANY(%s)
        """,(bulk,ids))
        assert compare(c,user)['overall']['response_count']==313



def test_dashboard_time_cursor_is_bounded_and_contains_only_needed_values(postgres):
    with postgres() as c:
        seed(c)
        user=c.execute("INSERT INTO users(username,email,password_hash) VALUES ('stream','stream@example.invalid','hash') RETURNING user_id").fetchone()['user_id']
        sid,ids=populate(c,user,True)
        for i in ids:answer(c,sid,i)
        class ProjectionOnly:
            def execute(self,query,params):
                assert 'reasoning' not in query and 'training_scenarios' not in query
                return c.execute(query,params)
            def cursor(self,**kwargs):
                assert kwargs=={'name':'dashboard_response_times'}
                return c.cursor(**kwargs)
        assert dashboard_summary(ProjectionOnly(),user)['overall']['average_response_time']==10
