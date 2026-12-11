"""Post-M9 functional correction: persisted resume and serialized UI session entry."""
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import secrets
import pytest
from psycopg.types.json import Jsonb
import gamification
import participants
from test_database import postgres,account_form
from test_control_schedule import application
from test_scenario_review import original_rows
from scenario_review import seed_review
from item_helpers import open_item,submit_item
from adaptive import CONTROL_SCHEDULE,balanced_plan_safe,pair_safe


def setup(app,postgres,group):
    password=secrets.token_urlsafe(24)
    with postgres() as c:
        seed_review(c,original_rows());record=participants.enroll(c,group,password)
    return record,password


def login(app,record,password):
    client=app.test_client()
    assert account_form(client,'/login',dict(email=record['email'],password=password)).status_code==302
    return client


def cookie(client):
    with client.session_transaction() as state:return dict(state)


def answer(client,postgres,position):
    state=cookie(client)
    with postgres() as c:
        plan=c.execute('SELECT scenario_ids FROM training_sessions WHERE session_id=%s',(state['training_session_id'],)).fetchone()['scenario_ids']
        truth=c.execute('SELECT is_phishing FROM training_scenarios WHERE scenario_id=%s',(plan[position],)).fetchone()['is_phishing']
    assert open_item(client,plan[position]).status_code==200
    state=cookie(client)
    payload=dict(scenario_id=plan[position],user_answer=truth,confidence_level=4,reasoning='Preserved synthetic persistence reasoning',form_token=state['active_form_token'])
    assert submit_item(client,payload).status_code==200
    return payload


def snapshot(postgres):
    tables=('training_sessions','training_responses','difficulty_evaluations','gamification_sessions','gamification_responses','learner_achievements','research_participants')
    with postgres() as c:return {t:c.execute('SELECT * FROM '+t+' ORDER BY 1').fetchall() for t in tables}


@pytest.mark.parametrize('group',['experimental','control'])
def test_logout_fresh_browser_resume_preserves_state_and_completes(postgres,monkeypatch,group):
    app=application(postgres,monkeypatch);record,password=setup(app,postgres,group)
    client=login(app,record,password);assert client.get('/inbox').status_code==200
    sid=cookie(client)['training_session_id'];nonce=cookie(client)['training_nonce']
    for i in range(5):answer(client,postgres,i)
    # Plain refresh retains the selected plan and does not duplicate rewards/decisions.
    before=snapshot(postgres)
    for _ in range(2):assert client.get('/inbox').status_code==200
    assert cookie(client)['training_nonce']==nonce and snapshot(postgres)==before
    assert account_form(client,'/logout').status_code==302
    assert 'user_id' not in cookie(client)
    client=login(app,record,password);assert 'training_session_id' not in cookie(client)
    assert client.get('/dashboard').status_code==200
    assert client.get('/training',follow_redirects=True).status_code==200
    restored=cookie(client);assert restored['training_session_id']==sid and restored['training_nonce']!=nonce
    assert not any(k in restored for k in ('active_item_ref','active_form_token','scenario_started_at'))
    assert snapshot(postgres)==before
    # A second independent browser also restores the same user-owned session.
    other=login(app,record,password);assert other.get('/inbox').status_code==200
    assert cookie(other)['training_session_id']==sid and snapshot(postgres)==before
    for i in range(5,10):answer(client,postgres,i)
    with postgres() as c:
        row=c.execute('SELECT * FROM training_sessions WHERE session_id=%s',(sid,)).fetchone()
        assert row['completed_at'] is not None and row['participant_id']==record['participant_id']
        responses=c.execute('SELECT * FROM training_responses WHERE session_id=%s ORDER BY response_id',(sid,)).fetchall()
        assert len(responses)==10 and all(r['reasoning']=='Preserved synthetic persistence reasoning' and r['confidence_level']==4 for r in responses)
        assert [dict(r) for r in responses[:5]]==[dict(r) for r in before['training_responses']]
        assert pair_safe(c,row['scenario_ids']) and balanced_plan_safe(c,row['scenario_ids'])
        expected=('intermediate',)*5+('advanced',)*5 if group=='experimental' else CONTROL_SCHEDULE
        assert tuple(r['difficulty_at_response'] for r in responses)==expected
        assert gamification.session_summary(c,row['user_id'],sid)['points']==1250
    # Refreshing completion does not create a session; an intentional POST may.
    assert client.get('/inbox').status_code==200 and cookie(client)['training_session_id']==sid
    token=cookie(client)['start_training_token']
    assert client.post('/training/start',data={'form_token':token}).status_code==302
    new_sid=cookie(client)['training_session_id'];assert new_sid!=sid
    # A stale completed-tab cookie follows the newer unfinished session instead.
    assert other.get('/inbox').status_code==200 and cookie(other)['training_session_id']==new_sid
    assert client.post('/training/start',data={'form_token':token}).status_code==302
    assert cookie(client)['training_session_id']==new_sid
    with postgres() as c:assert c.execute('SELECT count(*) AS n FROM training_sessions').fetchone()['n']==2


@pytest.mark.parametrize('group',['experimental','control'])
def test_concurrent_get_get_post_create_only_one_session(postgres,monkeypatch,group):
    app=application(postgres,monkeypatch);record,password=setup(app,postgres,group)
    clients=[login(app,record,password) for _ in range(3)]
    for client in clients:assert client.get('/dashboard').status_code==200
    barrier=Barrier(3)
    def enter(index):
        client=clients[index];barrier.wait(timeout=15)
        if index==2:response=client.post('/training/start',data={'form_token':cookie(client)['start_training_token']},follow_redirects=True)
        else:response=client.get('/inbox' if index==0 else '/training',follow_redirects=True)
        assert response.status_code==200
        return cookie(client)['training_session_id']
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures=[pool.submit(enter,i) for i in range(3)];ids=[f.result(timeout=60) for f in futures]
    assert len(set(ids))==1
    with postgres() as c:
        assert c.execute('SELECT count(*) AS n FROM training_sessions').fetchone()['n']==1
        assert c.execute('SELECT count(*) AS n FROM gamification_sessions').fetchone()['n']==1
    for client in clients:assert client.get('/inbox').status_code==200
    with postgres() as c:assert c.execute('SELECT count(*) AS n FROM training_sessions').fetchone()['n']==1


def test_existing_duplicates_and_foreign_cookie_are_not_rewritten(postgres,monkeypatch):
    app=application(postgres,monkeypatch);record,password=setup(app,postgres,'experimental')
    client=login(app,record,password);client.get('/inbox');first=cookie(client)['training_session_id']
    with postgres() as c:
        newer=c.execute("""INSERT INTO training_sessions(user_id,session_type,current_difficulty,study_group,algorithm_version,scenario_ids,participant_id)
            SELECT user_id,session_type,current_difficulty,study_group,NULL,scenario_ids,participant_id FROM training_sessions WHERE session_id=%s RETURNING session_id""",(first,)).fetchone()['session_id']
        foreign=participants.enroll(c,'control',secrets.token_urlsafe(24))
        foreign_uid=c.execute('SELECT user_id FROM research_participants WHERE participant_id=%s',(foreign['participant_id'],)).fetchone()['user_id']
        foreign_sid=c.execute("INSERT INTO training_sessions(user_id,session_type,study_group,participant_id) VALUES (%s,'training','control',%s) RETURNING session_id",(foreign_uid,foreign['participant_id'])).fetchone()['session_id']
    before=snapshot(postgres)
    assert client.get('/inbox').status_code==200 and cookie(client)['training_session_id']==first
    fresh=login(app,record,password);assert fresh.get('/inbox').status_code==200 and cookie(fresh)['training_session_id']==newer
    with fresh.session_transaction() as state:state['training_session_id']=foreign_sid
    assert fresh.get('/inbox').status_code==200 and cookie(fresh)['training_session_id']==newer
    assert snapshot(postgres)==before


def test_missing_plan_recovered_after_login_requires_explicit_start(postgres,monkeypatch):
    app=application(postgres,monkeypatch);record,password=setup(app,postgres,'experimental')
    with postgres() as c:
        uid=c.execute('SELECT user_id FROM research_participants WHERE participant_id=%s',(record['participant_id'],)).fetchone()['user_id']
        old=c.execute("INSERT INTO training_sessions(user_id,session_type,study_group,participant_id) VALUES (%s,'training','experimental',%s) RETURNING *",(uid,record['participant_id'])).fetchone()
    client=login(app,record,password)
    assert client.get('/inbox').status_code==409
    assert cookie(client)['training_session_id']==old['session_id']
    assert client.post('/training/start',data={'form_token':cookie(client)['start_training_token']}).status_code==302
    with postgres() as c:
        assert c.execute('SELECT * FROM training_sessions WHERE session_id=%s',(old['session_id'],)).fetchone()==old
        assert c.execute('SELECT count(*) AS n FROM training_sessions').fetchone()['n']==2


def test_concurrent_response_replay_and_resume_has_single_award_and_decision(postgres,monkeypatch):
    app=application(postgres,monkeypatch);record,password=setup(app,postgres,'experimental')
    client=login(app,record,password);client.get('/inbox');sid=cookie(client)['training_session_id']
    for i in range(4):answer(client,postgres,i)
    state=cookie(client)
    with postgres() as c:
        plan=c.execute('SELECT scenario_ids FROM training_sessions WHERE session_id=%s',(sid,)).fetchone()['scenario_ids']
        truth=c.execute('SELECT is_phishing FROM training_scenarios WHERE scenario_id=%s',(plan[4],)).fetchone()['is_phishing']
    assert open_item(client,plan[4]).status_code==200
    token=cookie(client)['active_form_token']
    replay=app.test_client();replay.set_cookie(app.config['SESSION_COOKIE_NAME'],client.get_cookie(app.config['SESSION_COOKIE_NAME']).value)
    resume=login(app,record,password);barrier=Barrier(3)
    def request(index):
        barrier.wait(timeout=15)
        if index==2:return resume.get('/inbox').status_code
        return submit_item((client,replay)[index],dict(scenario_id=plan[4],user_answer=truth,confidence_level=4,reasoning='Concurrent synthetic response',form_token=token)).status_code
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures=[pool.submit(request,i) for i in range(3)];codes=[f.result(timeout=60) for f in futures]
    assert codes[2]==200 and sorted(codes[:2]) in ([200,400],[200,302])
    with postgres() as c:
        assert c.execute('SELECT count(*) AS n FROM training_sessions').fetchone()['n']==1
        assert c.execute('SELECT count(*) AS n FROM training_responses WHERE session_id=%s',(sid,)).fetchone()['n']==5
        assert c.execute('SELECT count(*) AS n FROM difficulty_evaluations WHERE session_id=%s',(sid,)).fetchone()['n']==1
        assert gamification.session_summary(c,cookie(client)['user_id'],sid)['points']==500


@pytest.mark.parametrize('same',[True,False])
def test_cookie_binding_preserves_live_timer_or_clears_stale_form(same):
    import app
    with app.app.test_request_context('/'):
        from flask import session
        session.update(user_id=1,training_session_id=7 if same else 6,training_nonce='old-nonce',active_item_ref='old-ref',active_form_token='old-form',scenario_started_at=123)
        app.bind_training_session(dict(session_id=7,scenario_ids=[1,2]))
        assert session['training_session_id']==7 and session['training_scenario_ids']==[1,2]
        if same:assert session['scenario_started_at']==123 and session['training_nonce']=='old-nonce'
        else:assert 'scenario_started_at' not in session and 'active_form_token' not in session and session['training_nonce']!='old-nonce'
