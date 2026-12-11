"""T31–T35: synthetic-only rewards independent of adaptive/control decisions."""
import ast
from pathlib import Path

import pytest
from psycopg.types.json import Jsonb
import psycopg
import gamification as game
from adaptive import VERSION,CONTROL_SCHEDULE,balanced_session_scenarios,evaluate_session
from performance import complete_training_session
from test_database import postgres
from test_control_schedule import application,register_client
from test_adaptive import seed
from item_helpers import stored_plan,open_item,submit_item


@pytest.mark.parametrize('answer,correct,points,loss,expected',[
    (1,1,100,0,1),(0,1,100,0,0),(0,0,0,10000,1),(1,0,0,2500,0)])
def test_values_are_classification_only(answer,correct,points,loss,expected):
    assert game.reward_values(answer,correct)==dict(expected_classification=expected,is_correct=correct,points=points,financial_loss=loss)


@pytest.mark.parametrize('args,result',[( (7,10,5,10),True),((6,10,5,10),False),
    ((10,10,8,10),True),((5,10,7,10),False),((1,1,0,0),False)])
def test_improvement_exact_percentage_points(args,result):
    assert game.improved(*args)==result


@pytest.mark.parametrize('code,key,threshold',[
    ('first_defense','completed',1),('phishing_detective','phishing',10),
    ('trusted_inbox','legitimate',10),('perfect_defense','perfect',1),
    ('sharp_eye','streak',5),('dedicated_defender','completed',5),
    ('corporate_guardian','guardians',1)])
def test_each_badge_threshold(code,key,threshold):
    s=dict(completed=0,phishing=0,legitimate=0,perfect=0,streak=0,guardians=0)
    s[key]=threshold-1;assert code not in game.eligible_codes(s)
    s[key]=threshold;assert code in game.eligible_codes(s)
    assert 'getting_stronger' in game.eligible_codes(s,True)
    assert 'getting_stronger' not in game.eligible_codes(s,False)


def user(c,name='reward',group='experimental'):
    return c.execute('INSERT INTO users(username,email,password_hash,study_group) VALUES (%s,%s,%s,%s) RETURNING user_id',
        (name,name+'@example.invalid','synthetic-hash',group)).fetchone()['user_id']


def start(c,uid,group='experimental',enroll=True):
    ids=balanced_session_scenarios(c,uid,group)
    sid=c.execute('''INSERT INTO training_sessions(user_id,session_type,current_difficulty,study_group,algorithm_version,scenario_ids)
        VALUES (%s,'training','intermediate',%s,%s,%s) RETURNING session_id''',(uid,group,VERSION,Jsonb(ids))).fetchone()['session_id']
    if enroll:assert game.enroll_new_session(c,uid,sid)
    return sid,ids


def respond(c,uid,sid,item,correct=True):
    truth=c.execute('SELECT is_phishing FROM training_scenarios WHERE scenario_id=%s',(item,)).fetchone()['is_phishing']
    rid=c.execute('''INSERT INTO training_responses(session_id,scenario_id,user_answer,is_correct,confidence_level,response_time,difficulty_at_response,reasoning)
        SELECT %s,scenario_id,%s,%s,4,10,difficulty_level,'Synthetic reward fixture'
        FROM training_scenarios WHERE scenario_id=%s RETURNING response_id''',
        (sid,truth if correct else 1-truth,int(correct),item)).fetchone()['response_id']
    return rid,game.record_response(c,uid,rid)


def finish(c,uid,sid):
    assert complete_training_session(c,uid,sid)
    return game.finalize_session(c,uid,sid)


def test_persistence_badges_points_duplicate_safety_and_budget_reset(postgres):
    with postgres() as c:
        seed(c);uid=user(c)
        first,ids=start(c,uid)
        for index,item in enumerate(ids):
            rid,receipt=respond(c,uid,first,item)
            assert receipt['points']==100 and receipt['financial_loss']==0
            before=game.stats(c,uid)
            assert game.record_response(c,uid,rid)['new_badges']==[]
            assert game.stats(c,uid)==before
        assert finish(c,uid,first)['bonus']==250
        assert finish(c,uid,first)==dict(bonus=0,new_badges=[])
        summary=game.session_summary(c,uid,first)
        assert summary['points']==1250 and summary['budget_remaining']==100000
        codes={r['achievement_code'] for r in c.execute('SELECT * FROM learner_achievements')}
        assert {'first_defense','perfect_defense','sharp_eye','corporate_guardian'}<=codes
        for n in range(4):
            sid,ids=start(c,uid)
            for item in ids:respond(c,uid,sid,item)
            finish(c,uid,sid)
        d=game.dashboard(c,uid)
        assert d['points']==6250
        assert all(b['earned'] for b in d['badges'] if b['code']!='getting_stronger')
        assert len(c.execute('SELECT * FROM learner_achievements').fetchall())==7
        sid,ids=start(c,uid)
        assert game.session_summary(c,uid,sid)['budget_remaining']==100000
    # New connection: persisted values survive process/request boundaries.
    with postgres() as c:assert game.dashboard(c,uid)['points']==6250


def test_losses_streak_reset_account_isolation_and_no_historical_backfill(postgres):
    with postgres() as c:
        seed(c);uid=user(c);other=user(c,'other-reward')
        old,ids=start(c,uid,enroll=False)
        for item in ids:respond(c,uid,old,item)
        finish(c,uid,old)
        assert game.stats(c,uid)['points']==0 and game.session_summary(c,uid,old) is None
        assert not game.enroll_new_session(c,uid,old)
        sid,ids=start(c,uid)
        for i,item in enumerate(ids):
            rid,receipt=respond(c,uid,sid,item,i not in (3,7))
            if i in (3,7):
                before=game.session_summary(c,uid,sid)
                assert game.record_response(c,uid,rid)['financial_loss']==receipt['financial_loss']
                assert not game.enroll_new_session(c,uid,sid)  # Resume cannot reset funds.
                assert game.session_summary(c,uid,sid)==before
        finish(c,uid,sid)
        assert game.stats(c,uid)['points']==1050
        assert game.stats(c,uid)['streak']==3  # No five-run across the wrong answers.
        budget=game.session_summary(c,uid,sid)
        assert budget['budget_remaining']==100000-budget['missed_phishing']*10000-budget['false_alarms']*2500
        assert game.session_summary(c,other,sid) is None
        rid=c.execute('SELECT response_id FROM training_responses WHERE session_id=%s LIMIT 1',(sid,)).fetchone()['response_id']
        assert game.record_response(c,other,rid) is None
        assert game.dashboard(c,other)['points']==0
        assert c.execute('SELECT count(*) AS n FROM gamification_responses WHERE session_id=%s',(old,)).fetchone()['n']==0
        assert game.dashboard(c,uid)['current'] is None


def test_getting_stronger_uses_previous_eligible_session_and_streak_does_not_cross_sessions(postgres):
    with postgres() as c:
        seed(c);uid=user(c)
        for correct_count in (5,7,6):
            sid,ids=start(c,uid)
            for i,item in enumerate(ids):respond(c,uid,sid,item,i<correct_count)
            result=finish(c,uid,sid)
            if correct_count==5:assert 'Getting Stronger' not in result['new_badges']
            if correct_count==7:assert 'Getting Stronger' in result['new_badges']
        assert c.execute("SELECT count(*) AS n FROM learner_achievements WHERE achievement_code='getting_stronger'").fetchone()['n']==1
        # A completed historical session did not enter any cumulative counter.
        assert game.stats(c,uid)['completed']==3


def test_atomic_rollback_and_database_constraints(postgres):
    with postgres() as c:
        seed(c);uid=user(c);sid,ids=start(c,uid)
    with pytest.raises(RuntimeError):
        with postgres() as c:
            respond(c,uid,sid,ids[0]);raise RuntimeError('Synthetic rollback')
    with postgres() as c:
        assert game.stats(c,uid)['points']==0
        assert c.execute('SELECT count(*) AS n FROM training_responses').fetchone()['n']==0
        assert game.finalize_session(c,uid,sid)['bonus']==0
    with pytest.raises(psycopg.errors.CheckViolation):
        with postgres() as c:c.execute('UPDATE gamification_sessions SET budget_remaining=-1 WHERE session_id=%s',(sid,))
    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        with postgres() as c:c.execute('UPDATE gamification_sessions SET user_id=%s WHERE session_id=%s',(uid+999,sid))
    with postgres() as c:rid,_=respond(c,uid,sid,ids[0])
    with pytest.raises(psycopg.errors.CheckViolation):
        with postgres() as c:c.execute('UPDATE gamification_responses SET points=999 WHERE response_id=%s',(rid,))
    with pytest.raises(psycopg.errors.CheckViolation):
        with postgres() as c:c.execute('UPDATE gamification_responses SET financial_loss=2500 WHERE response_id=%s',(rid,))


@pytest.mark.parametrize('group',['experimental','control'])
@pytest.mark.parametrize('correct_mode',[True,False])
def test_browser_workflow_same_rewards_protocol_independence_and_refresh(postgres,monkeypatch,group,correct_mode):
    app=application(postgres,monkeypatch)
    with postgres() as c:seed(c)
    client=register_client(app,postgres,'reward-browser',group)
    assert client.get('/inbox').status_code==200
    with client.session_transaction() as state:sid=state['training_session_id']
    original=None
    for i in range(10):
        with client.session_transaction() as state:ids=stored_plan(postgres,state)
        if original is None:original=ids
        item=ids[i];assert open_item(client,item).status_code==200
        with client.session_transaction() as state:token=state['active_form_token']
        with postgres() as c:truth=c.execute('SELECT is_phishing FROM training_scenarios WHERE scenario_id=%s',(item,)).fetchone()['is_phishing']
        payload=dict(scenario_id=item,user_answer=truth if correct_mode else 1-truth,confidence_level=4,reasoning='Synthetic reward browser',form_token=token,points='999999',financial_loss='0')
        response=submit_item(client,payload)
        assert response.status_code==200 and b'Fictional Evercrest Group' in response.data
        assert submit_item(client,payload).status_code==400
        if i==4:
            with postgres() as c:
                training=c.execute('SELECT * FROM training_sessions WHERE session_id=%s',(sid,)).fetchone()
                assert training['current_difficulty']==(('advanced' if correct_mode else 'beginner') if group=='experimental' else 'beginner')
                if group=='control':assert training['scenario_ids']==original
    for _ in range(2):assert client.get('/dashboard').status_code==200
    result=client.get('/results?session_id='+str(sid));assert format(1250 if correct_mode else 250, ',').encode() in result.data
    with postgres() as c:
        uid=c.execute('SELECT user_id FROM users').fetchone()['user_id']
        assert game.stats(c,uid)['points']==(1250 if correct_mode else 250)
        assert game.session_summary(c,uid,sid)['budget_remaining']==(100000 if correct_mode else 37500)
        rows=c.execute('SELECT difficulty_at_response FROM training_responses WHERE session_id=%s ORDER BY response_id',(sid,)).fetchall()
        expected=CONTROL_SCHEDULE if group=='control' else ('intermediate',)*5+(('advanced' if correct_mode else 'beginner'),)*5
        assert tuple(r['difficulty_at_response'] for r in rows)==expected


@pytest.mark.parametrize('answer,correct',[(True,1),(0,True),(2,1),(0,None)])
def test_invalid_trusted_results_rejected(answer,correct):
    with pytest.raises(ValueError):game.reward_values(answer,correct)


def test_missing_migration_preserves_training_without_rewards(postgres,monkeypatch):
    from psycopg import sql
    app=application(postgres,monkeypatch)
    with postgres() as c:
        seed(c)
        for table in ('learner_achievements','gamification_responses','gamification_sessions'):
            c.execute(sql.SQL('DROP TABLE {}').format(sql.Identifier(table)))
        assert not game.available(c)
    client=register_client(app,postgres,'no-reward-schema','experimental')
    assert b'Rewards are not enabled' in client.get('/dashboard').data
    assert client.get('/inbox').status_code==200
    with client.session_transaction() as state:ids=stored_plan(postgres,state)
    assert open_item(client,ids[0]).status_code==200
    with client.session_transaction() as state:token=state['active_form_token']
    result=submit_item(client,dict(scenario_id=ids[0],user_answer=1,confidence_level=4,reasoning='Synthetic old schema',form_token=token))
    assert result.status_code==200 and b'Training rewards' not in result.data


def test_streak_is_session_local_and_legacy_in_progress_never_enrolled(postgres):
    with postgres() as c:
        seed(c);uid=user(c)
        old,ids=start(c,uid,enroll=False)
        respond(c,uid,old,ids[0])
        assert not game.enroll_new_session(c,uid,old)
        for first_four in (False,True):
            sid,ids=start(c,uid)
            for i,item in enumerate(ids):respond(c,uid,sid,item,i<4 if first_four else i>=6)
            finish(c,uid,sid)
        assert game.stats(c,uid)['streak']==4
        assert not c.execute("SELECT 1 FROM learner_achievements WHERE user_id=%s AND achievement_code='sharp_eye'",(uid,)).fetchone()
