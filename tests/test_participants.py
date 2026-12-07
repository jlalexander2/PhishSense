"""Offline participant primitives; no enrollment or group reassignment occurs."""
import pytest
import participants


def test_opaque_identifier_has_no_group_or_personal_input(monkeypatch):
    monkeypatch.setattr(participants.secrets, 'token_hex', lambda size: '012345abcdef')
    assert participants.new_participant_username() == 'P-012345ABCDEF'
    assert participants.valid_participant_username('P-012345ABCDEF')
    for invalid in (None, 12, 'P-012345ABCDEF\n', 'experimental-001', 'Alice', 'P-012345abcdef'):
        assert not participants.valid_participant_username(invalid)


def test_groups_must_be_explicit_and_match_protocol():
    for group in ('experimental', 'control'):
        assert participants.validate_research_group(group) == group
    for invalid in (None, '', 'unassigned', 'random', 'Experimental', 1):
        with pytest.raises(ValueError):participants.validate_research_group(invalid)


def test_slots_handle_empty_partial_and_full_groups_without_mutation():
    assert participants.available_group_slot([]) == 1
    occupied = [1, 2, 4, 4]
    assert participants.available_group_slot(occupied) == 3
    assert occupied == [1, 2, 4, 4]
    assert participants.available_group_slot(range(1, 15)) == 15
    assert participants.available_group_slot(range(1, 16)) is None


def test_invalid_slots_are_rejected():
    for invalid in (True, 0, 16, -1, '1', 1.5, None):
        with pytest.raises(ValueError):participants.available_group_slot([invalid])


from test_database import postgres
from test_adaptive import seed
from test_control_schedule import application
from test_database import account_form
from item_helpers import stored_plan,open_item,submit_item
import psycopg


def test_enrollment_capacity_and_immutable_identity(postgres):
    with postgres() as c:
        for group in ('experimental','control'):
            for _ in range(15):participants.enroll(c,group,'Synthetic-only-password')
        assert c.execute('SELECT count(*) AS n FROM research_participants').fetchone()['n']==30
        for group in ('experimental','control'):
            with pytest.raises(ValueError,match='full'):participants.enroll(c,group,'Synthetic-only-password')
        row=c.execute('SELECT * FROM research_participants LIMIT 1').fetchone()
    with pytest.raises(psycopg.errors.CheckViolation):
        with postgres() as c:c.execute("UPDATE research_participants SET study_group='control' WHERE participant_id=%s",(row['participant_id'],))
    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        with postgres() as c:c.execute("UPDATE users SET study_group='unassigned' WHERE user_id=%s",(row['user_id'],))
    with postgres() as c:
        assert c.execute('SELECT count(*) AS n FROM research_participants').fetchone()['n']==30


@pytest.mark.parametrize('group',['experimental','control'])
def test_enrolled_training_linkage_and_learner_cannot_choose_group(postgres,monkeypatch,group):
    app=application(postgres,monkeypatch)
    with postgres() as c:
        seed(c);record=participants.enroll(c,group,'Synthetic-only-password')
    client=app.test_client()
    response=account_form(client,'/login',dict(email=record['email'],password='Synthetic-only-password',study_group='unassigned'))
    assert response.status_code==302
    assert client.get('/inbox').status_code==200
    with client.session_transaction() as state:sid=state['training_session_id']
    for i in range(10):
        with client.session_transaction() as state:ids=stored_plan(postgres,state)
        assert open_item(client,ids[i]).status_code==200
        with client.session_transaction() as state:token=state['active_form_token']
        with postgres() as c:
            truth=c.execute('SELECT is_phishing FROM training_scenarios WHERE scenario_id=%s',(ids[i],)).fetchone()['is_phishing']
        assert submit_item(client,dict(scenario_id=ids[i],user_answer=truth,reasoning='Synthetic participant reasoning',confidence_level=4,form_token=token,study_group='unassigned',participant_id=99999)).status_code==200
    assert client.get('/results?session_id='+str(sid)).status_code==200
    assert client.get('/dashboard').status_code==200
    with postgres() as c:
        rows=c.execute('''SELECT t.participant_id,t.study_group,t.completed_at,r.reasoning,r.confidence_level,r.response_time,r.difficulty_at_response
            FROM training_sessions t JOIN training_responses r USING(session_id) WHERE session_id=%s ORDER BY response_id''',(sid,)).fetchall()
        assert len(rows)==10
        assert all(r['participant_id']==record['participant_id'] and r['study_group']==group and r['completed_at'] is not None for r in rows)
        assert all(r['confidence_level']==4 and r['response_time']>=0 and r['reasoning']=='Synthetic participant reasoning' for r in rows)
        expected=('intermediate',)*5+('advanced',)*5 if group=='experimental' else ('intermediate',)*5+('beginner','advanced','intermediate','beginner','advanced')
        assert tuple(r['difficulty_at_response'] for r in rows)==expected
    other=app.test_client();other.get('/login')
    with other.session_transaction() as state:state['user_id']=99999
    assert other.get('/results?session_id='+str(sid)).status_code==404


def test_historical_records_not_enrolled_or_backfilled(postgres):
    with postgres() as c:
        c.execute("INSERT INTO users(username,email,password_hash) VALUES ('legacy','legacy@example.invalid','synthetic')")
        uid=c.execute('SELECT user_id FROM users').fetchone()['user_id']
        sid=c.execute("INSERT INTO training_sessions(user_id,session_type) VALUES (%s,'training') RETURNING session_id",(uid,)).fetchone()['session_id']
        participants.enroll(c,'experimental','Synthetic-only-password')
        assert participants.enrollment_for_user(c,uid) is None
        row=c.execute('SELECT * FROM training_sessions WHERE session_id=%s',(sid,)).fetchone()
        assert row['participant_id'] is None and row['study_group']=='unassigned'
