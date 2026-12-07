"""Additional T36–T40 concurrency, integrity and authorization verification."""
import json
import secrets
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from pathlib import Path
from unittest.mock import MagicMock
import pytest
import psycopg
import participants
import gamification
from scripts.manage_participants import read_review_state,verify_schema_ownership,write_credentials
from test_database import postgres,account_form
from test_control_schedule import application
from test_adaptive import seed
from test_gamification import respond,finish
from item_helpers import stored_plan,reference,open_item,submit_item


@pytest.mark.parametrize('group',['experimental','control'])
def test_simultaneous_last_slot_enrollment_is_atomic(postgres,group):
    with postgres() as c:
        for _ in range(14):participants.enroll(c,group,'Synthetic-password-only')
    barrier=Barrier(2)
    def enroll_one():
        try:
            with postgres() as c:
                c.execute("SET LOCAL lock_timeout='10s'")
                barrier.wait(timeout=10)
                participants.enroll(c,group,'Synthetic-password-only')
            return 'enrolled'
        except ValueError as e:
            assert str(e)=='The selected research group is full.'
            return 'full'
    with ThreadPoolExecutor(max_workers=2) as executor:
        futures=[executor.submit(enroll_one) for _ in range(2)]
        assert sorted(f.result(timeout=45) for f in futures)==['enrolled','full']
    with postgres() as c:
        rows=c.execute('SELECT participant_username,group_slot FROM research_participants').fetchall()
        assert len(rows)==15 and len({r['participant_username'] for r in rows})==15
        assert {r['group_slot'] for r in rows}==set(range(1,16))
        assert c.execute('SELECT count(*) AS n FROM users').fetchone()['n']==15


def test_duplicate_identity_and_account_enrollment_rejected(postgres,monkeypatch):
    username='P-012345ABCDEF'
    monkeypatch.setattr(participants,'new_participant_username',lambda:username)
    with postgres() as c:participants.enroll(c,'experimental','Synthetic-password-only')
    with pytest.raises(psycopg.errors.UniqueViolation):
        with postgres() as c:participants.enroll(c,'control','Synthetic-password-only')
    with pytest.raises(psycopg.errors.UniqueViolation):
        with postgres() as c:
            c.execute('''INSERT INTO research_participants(user_id,participant_username,study_group,group_slot)
                SELECT user_id,participant_username,study_group,2 FROM research_participants''')
    with postgres() as c:
        assert c.execute('SELECT count(*) AS n FROM users').fetchone()['n']==1
        assert c.execute('SELECT count(*) AS n FROM research_participants').fetchone()['n']==1


def test_failures_after_account_insert_leave_no_orphans(postgres):
    class FailEnrollmentInsert:
        def __init__(self,c):self.conn=c
        def execute(self,query,*args):
            if query.startswith('INSERT INTO research_participants'):raise RuntimeError('Injected enrollment failure')
            return self.conn.execute(query,*args)
    with pytest.raises(RuntimeError,match='Injected'):
        with postgres() as c:participants.enroll(FailEnrollmentInsert(c),'control','Synthetic-password-only')
    with pytest.raises(OSError):
        with postgres() as c:
            participants.enroll(c,'experimental','Synthetic-password-only')
            raise OSError('Injected credential-file failure before commit')
    with postgres() as c:
        assert c.execute('SELECT count(*) AS n FROM users').fetchone()['n']==0
        assert c.execute('SELECT count(*) AS n FROM research_participants').fetchone()['n']==0


def login(app,record):
    client=app.test_client()
    assert account_form(client,'/login',dict(email=record['email'],password='Synthetic-password-only')).status_code==302
    return client


@pytest.mark.parametrize('group',['experimental','control'])
def test_multiple_sessions_identity_balancing_metrics_rewards_and_isolation(postgres,monkeypatch,group):
    app=application(postgres,monkeypatch)
    with postgres() as c:
        seed(c);a=participants.enroll(c,group,'Synthetic-password-only')
        b=participants.enroll(c,'control' if group=='experimental' else 'experimental','Synthetic-password-only')
        uid=c.execute('SELECT user_id FROM research_participants WHERE participant_id=%s',(a['participant_id'],)).fetchone()['user_id']
    client=login(app,a);other=login(app,b)
    snapshots=[]
    for session_index in range(2):
        if session_index:
            with client.session_transaction() as state:token=state['start_training_token']
            assert client.post('/training/start',data={'form_token':token,'study_group':'unassigned','participant_id':b['participant_id']}).status_code==302
        assert client.get('/inbox').status_code==200
        with client.session_transaction() as state:sid=state['training_session_id']
        for i in range(10):
            with client.session_transaction() as state:ids=stored_plan(postgres,state)
            assert open_item(client,ids[i]).status_code==200
            with client.session_transaction() as state:token=state['active_form_token']
            with postgres() as c:truth=c.execute('SELECT is_phishing FROM training_scenarios WHERE scenario_id=%s',(ids[i],)).fetchone()['is_phishing']
            # Server-signed test cookie includes hostile group/participant metadata;
            # the server must ignore it as an authority for database assignment.
            with client.session_transaction() as state:
                state['study_group']='unassigned';state['participant_id']=b['participant_id']
            assert submit_item(client,dict(scenario_id=ids[i],user_answer=truth,reasoning='Private synthetic reasoning A',confidence_level=4,form_token=token,study_group='unassigned',participant_id=b['participant_id'])).status_code==200
        with postgres() as c:
            row=c.execute('SELECT * FROM training_sessions WHERE session_id=%s',(sid,)).fetchone()
            assert row['participant_id']==a['participant_id'] and row['study_group']==group
            assert row['completed_at'] is not None
            assert gamification.session_summary(c,uid,sid)['points']==1250
            counts=c.execute('''SELECT sum(s.is_phishing) AS phishing,count(*) AS n FROM training_responses r
                JOIN training_scenarios s USING(scenario_id) WHERE session_id=%s''',(sid,)).fetchone()
            assert counts['phishing']==5 and counts['n']==10
            responses=c.execute('SELECT * FROM training_responses WHERE session_id=%s ORDER BY response_id',(sid,)).fetchall()
            snapshots.append((dict(row),[dict(r) for r in responses]))
        assert client.get('/results?session_id='+str(sid)).status_code==200
        assert other.get('/results?session_id='+str(sid)).status_code==404
        assert other.get('/history?user_id='+str(uid)).status_code==200
        assert b'Private synthetic reasoning A' not in other.get('/history').data
        # A valid other learner with a forged foreign session ID cannot read/write it.
        assert other.get('/inbox').status_code==200
        with other.session_transaction() as state:
            state['training_session_id']=sid;state['training_scenario_ids']=ids
        assert other.get('/training',query_string={'item_ref':reference(client,ids[0])}).status_code==302
        assert other.get('/mistakes?user_id='+str(uid)).status_code==200
    with postgres() as c:
        assert gamification.stats(c,uid)['points']==2500
        other_uid=c.execute('SELECT user_id FROM research_participants WHERE participant_id=%s',(b['participant_id'],)).fetchone()['user_id']
        assert gamification.stats(c,other_uid)['points']==0
        assert gamification.session_summary(c,other_uid,snapshots[0][0]['session_id']) is None
        before,responses=snapshots[0]
        assert dict(c.execute('SELECT * FROM training_sessions WHERE session_id=%s',(before['session_id'],)).fetchone())==before
        assert [dict(r) for r in c.execute('SELECT * FROM training_responses WHERE session_id=%s ORDER BY response_id',(before['session_id'],))]==responses


def state_file(tmp_path):
    folder=tmp_path/'private';folder.mkdir(mode=0o700)
    path=folder/'state.json'
    value=dict(schema='phishsense_review_'+'a'*32,project='b'*20,ownership='c'*64)
    path.write_text(json.dumps(value));path.chmod(0o600)
    return path,value


@pytest.mark.parametrize('field,value',[('schema','public'),('project','wrong'),('ownership',''),('schema','phishsense_review_x;DROP SCHEMA public')])
def test_hostile_cli_state_rejected_offline(tmp_path,field,value):
    path,state=state_file(tmp_path);state[field]=value;path.write_text(json.dumps(state))
    with pytest.raises(ValueError):read_review_state(path,'b'*20)


def test_cli_state_permissions_symlink_size_and_directory(tmp_path):
    path,state=state_file(tmp_path)
    assert read_review_state(path,'b'*20)[1]==state
    path.chmod(0o644)
    with pytest.raises(ValueError):read_review_state(path,'b'*20)
    path.chmod(0o600);link=path.parent/'link';link.symlink_to(path)
    with pytest.raises(OSError):read_review_state(link,'b'*20)
    path.write_text('x'*8193)
    with pytest.raises(ValueError):read_review_state(path,'b'*20)
    path.parent.chmod(0o755)
    with pytest.raises(ValueError):read_review_state(path,'b'*20)


def test_wrong_schema_owner_never_authorizes_cleanup():
    conn=MagicMock();state={'schema':'phishsense_review_'+'a'*32,'ownership':'b'*64}
    for marker in (None,{'owner':None},{'owner':'c'*64}):
        conn.execute.return_value.fetchone.return_value=marker
        with pytest.raises(ValueError):verify_schema_ownership(conn,state)
    assert all(call.args[0].startswith('SELECT ') for call in conn.execute.call_args_list)


def test_credentials_private_non_overwriting_and_not_logged(tmp_path,capsys):
    folder=tmp_path/'private';folder.mkdir(mode=0o700)
    password=secrets.token_urlsafe(24)
    record=dict(participant_username='P-012345ABCDEF',email='p-012345abcdef@participants.example.invalid',study_group='control')
    path=folder/'credentials.txt';write_credentials(path,record,password)
    assert path.stat().st_mode & 0o777==0o600
    assert password in path.read_text() and password not in capsys.readouterr().out
    with pytest.raises(FileExistsError):write_credentials(path,record,password)
    assert path.read_text().count(password)==1


def test_additive_migration_preserves_populated_v070_records_and_rewards(postgres):
    """Apply 007 to actual v0.7.0 DDL in the already-owned disposable schema."""
    import subprocess,re
    from psycopg import sql
    from test_gamification import user,start
    baseline=subprocess.check_output(['git','show','v0.7.0:schema.sql'],text=True)
    with postgres() as c:
        namespace=c.execute('SELECT current_schema() AS name').fetchone()['name']
        assert re.fullmatch(r'phishsense_test_[0-9a-f]{32}',namespace)
        c.execute(sql.SQL('DROP SCHEMA {} CASCADE').format(sql.Identifier(namespace)))
        c.execute(sql.SQL('CREATE SCHEMA {}').format(sql.Identifier(namespace)))
        c.execute(sql.SQL('SET search_path TO {}').format(sql.Identifier(namespace)))
        c.execute(baseline)
        seed(c);uid=user(c,'historical-migration','control');sid,ids=start(c,uid,'control')
        for item in ids:respond(c,uid,sid,item)
        finish(c,uid,sid)
        tables=('users','training_scenarios','training_sessions','training_responses','difficulty_evaluations',
                'gamification_sessions','gamification_responses','learner_achievements')
        snapshots={t:[dict(r) for r in c.execute(sql.SQL('SELECT * FROM {} ORDER BY 1').format(sql.Identifier(t)))] for t in tables}
        reward_before=gamification.stats(c,uid)
        c.execute(Path('migrations/007_research_participants.sql').read_text())
        for table in tables:
            after=[dict(r) for r in c.execute(sql.SQL('SELECT * FROM {} ORDER BY 1').format(sql.Identifier(table)))]
            if table=='training_sessions':
                assert all(row.pop('participant_id') is None for row in after)
            assert after==snapshots[table]
        assert c.execute('SELECT count(*) AS n FROM research_participants').fetchone()['n']==0
        assert participants.enrollment_for_user(c,uid) is None
        assert gamification.stats(c,uid)==reward_before


@pytest.mark.parametrize('kind',['directory','fifo','invalid_json'])
def test_nonregular_and_malformed_state_cannot_block_or_leak_fd(tmp_path,monkeypatch,kind):
    import os
    from scripts import manage_participants as cli
    path,state=state_file(tmp_path)
    if kind=='directory':path.unlink();path.mkdir(mode=0o700)
    elif kind=='fifo':path.unlink();os.mkfifo(path,0o600)
    else:path.write_text('not valid JSON')
    opened=[];original=cli.os.open
    def record_fd(*args,**kwargs):
        fd=original(*args,**kwargs);opened.append(fd);return fd
    monkeypatch.setattr(cli.os,'open',record_fd)
    with pytest.raises(ValueError):read_review_state(path,'b'*20)
    assert len(opened)==1
    with pytest.raises(OSError):os.fstat(opened[0])
