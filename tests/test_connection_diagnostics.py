"""Offline tests; no real connection, fixture schema or SQL server is used."""
import json
from types import SimpleNamespace
from unittest.mock import MagicMock
import pytest
import test_diagnostics as d


def connection():
    c=MagicMock();c.closed=False;c.info.transaction_status.name='INTRANS'
    c.close.side_effect=lambda:setattr(c,'closed',True)
    c.__exit__.side_effect=lambda *args:c.close()
    return c


def test_schema_selection_failure_closes_and_preserves_exception():
    c=connection();error=RuntimeError('schema failed');c.execute.side_effect=error
    with pytest.raises(RuntimeError) as caught:d.scoped_connection(lambda:c,'synthetic')
    assert caught.value is error;c.close.assert_called_once()


def test_schema_selection_success_keeps_caller_ownership():
    c=connection();assert d.scoped_connection(lambda:c,'synthetic') is c
    c.close.assert_not_called()


@pytest.mark.parametrize('mode',['close','context','exception'])
def test_tracking_close_lifetime_and_context_exception(tmp_path,mode):
    r=d.Recorder(tmp_path/'run');c=connection();tracked=r.connect(lambda:c)
    assert r.active==r.high_water==r.successes==1
    if mode=='close':tracked.close();tracked.close()
    elif mode=='context':
        with tracked as entered:assert entered is tracked
    else:
        with pytest.raises(ValueError):
            with tracked:raise ValueError('synthetic')
    assert r.active==0
    events=[json.loads(x) for x in r.events.read_text().splitlines()]
    closed=[x for x in events if x['event']=='closed']
    assert len(closed)==1 and closed[0]['lifetime']>=0 and closed[0]['transaction']=='INTRANS'
    assert all('timestamp' in x and 'phase' in x for x in events)
    assert r.directory.stat().st_mode & 0o777==0o700
    assert r.events.stat().st_mode & 0o777==0o600


def test_connection_failure_is_sanitized_and_propagates(tmp_path):
    r=d.Recorder(tmp_path/'run');error=RuntimeError('connection refused SECRET postgres://password')
    def fail():raise error
    with pytest.raises(RuntimeError) as caught:r.connect(fail)
    assert caught.value is error
    assert (r.attempts,r.successes,r.failures,r.active)==(1,0,1,0)
    assert r.refused and 'SECRET' not in r.events.read_text() and 'password' not in r.events.read_text()


@pytest.mark.parametrize('after,status',[(set(),'confirmed'),({'phishsense_test_'+'a'*32},'incomplete')])
def test_inventory_only_reports_owned_cleanup(tmp_path,after,status):
    r=d.Recorder(tmp_path/'run');r.schema('phishsense_test_'+'a'*32,'created')
    d.inventory_result(r,set(),after)
    assert r.cleanup==status


def test_unknown_schema_is_not_claimed_or_removed(tmp_path):
    r=d.Recorder(tmp_path/'run');name='unrelated'
    d.inventory_result(r,{name},{name})
    assert r.cleanup=='confirmed' and not r.schemas
    d.inventory_result(r,set(),{name})
    assert r.cleanup=='incomplete' and not r.schemas


def test_unverified_cleanup_is_default_and_durable(tmp_path):
    r=d.Recorder(tmp_path/'run');r.schema('phishsense_test_'+'b'*32,'creation_intent')
    assert json.loads((r.directory/'manifest.json').read_text())['cleanup']=='unverified'
    with pytest.raises(ValueError):r.schema('public','created')


def test_schema_failure_remains_primary_if_close_also_fails():
    c=connection();error=ValueError('selection');c.execute.side_effect=error
    c.close.side_effect=RuntimeError('close')
    with pytest.raises(ValueError) as caught:d.scoped_connection(lambda:c,'synthetic')
    assert caught.value is error;c.close.assert_called_once()


def runner(monkeypatch,tmp_path):
    import scripts.validate_milestone6 as module
    r=d.Recorder(tmp_path/'run')
    monkeypatch.setattr(module.diagnostics,'Recorder',lambda:r)
    monkeypatch.setattr(module,'require_test_target',lambda:'postgresql://postgres.'+'a'*20+'@unit.pooler.supabase.com:5432/postgres')
    monkeypatch.setattr(module.socket,'getaddrinfo',lambda *args,**kw:[(None,None,None,None,('127.0.0.1',5432))])
    monkeypatch.setattr(module.sys,'argv',['validate_milestone6.py','synthetic-test'])
    return module,r


def test_runner_final_inventory_after_test_exception(monkeypatch,tmp_path):
    module,r=runner(monkeypatch,tmp_path);calls=[]
    def inventory():calls.append(1);return set(),0
    monkeypatch.setattr(module,'inventory',inventory)
    def fail(*args,**kwargs):raise RuntimeError('test infrastructure exception')
    monkeypatch.setattr(module.pytest,'main',fail)
    assert module.main()==1 and len(calls)==2 and r.cleanup=='confirmed'


def test_runner_refusal_skips_new_handshake_and_marks_unverified(monkeypatch,tmp_path):
    module,r=runner(monkeypatch,tmp_path);calls=[]
    def inventory():calls.append(1);return set(),0
    monkeypatch.setattr(module,'inventory',inventory)
    def refused(*args,**kwargs):r.refused=True;return 1
    monkeypatch.setattr(module.pytest,'main',refused)
    assert module.main()==1 and len(calls)==1 and r.cleanup=='unverified'


def test_runner_failed_final_inventory_is_not_confirmed(monkeypatch,tmp_path):
    module,r=runner(monkeypatch,tmp_path);calls=[]
    def inventory():
        calls.append(1)
        if len(calls)==2:raise RuntimeError('connection refused sensitive')
        return set(),0
    monkeypatch.setattr(module,'inventory',inventory)
    monkeypatch.setattr(module.pytest,'main',lambda *a,**kw:0)
    assert module.main()==1 and r.cleanup=='unverified'
    assert 'sensitive' not in r.events.read_text()


@pytest.mark.parametrize('prefix,expected_tests',[('phishsense_review_',1),('phishsense_test_',0)])
def test_runner_preserves_preexisting_namespaces(monkeypatch,tmp_path,prefix,expected_tests):
    module,r=runner(monkeypatch,tmp_path);calls=[]
    monkeypatch.setattr(module,'inventory',lambda:({prefix+'c'*32},0))
    def tests(*args,**kwargs):calls.append(1);return 0
    monkeypatch.setattr(module.pytest,'main',tests)
    result=module.main()
    assert len(calls)==expected_tests and result==(0 if expected_tests else 1)
    assert r.cleanup=='confirmed' and not r.schemas


def test_runner_keeps_original_identity_for_fixture_separation(monkeypatch,tmp_path):
    import os
    module,r=runner(monkeypatch,tmp_path)
    production_identity='postgresql://production-placeholder.invalid/original'
    monkeypatch.setenv('DATABASE_URL',production_identity)
    inventories=[]
    def inventory():
        inventories.append(os.environ['DATABASE_URL'])
        assert os.environ['DATABASE_URL']!=production_identity
        return set(),0
    def tests(*args,**kwargs):
        assert os.environ['DATABASE_URL']==production_identity
        return 0
    monkeypatch.setattr(module,'inventory',inventory)
    monkeypatch.setattr(module.pytest,'main',tests)
    assert module.main()==0 and len(inventories)==2
    assert os.environ['DATABASE_URL']==production_identity


def test_nested_runner_restores_outer_fixture_recorder(monkeypatch,tmp_path):
    module,r=runner(monkeypatch,tmp_path)
    outer=object();monkeypatch.setattr(d,'CURRENT',outer)
    monkeypatch.setattr(module,'inventory',lambda:(set(),0))
    monkeypatch.setattr(module.pytest,'main',lambda *a,**kw:0)
    assert module.main()==0 and d.CURRENT is outer


def test_concurrent_instrumentation_preserves_native_overlap_and_manifest(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    r=d.Recorder(tmp_path/'run');barrier=Barrier(2)
    def native():
        barrier.wait(timeout=5)  # Fails if instrumentation serializes native connect.
        return connection()
    def worker():
        with r.connect(native):pass
    with ThreadPoolExecutor(max_workers=2) as executor:
        list(executor.map(lambda _:worker(),range(2)))
    value=json.loads((r.directory/'manifest.json').read_text())
    assert value['attempts']==value['successes']==2
    assert value['active']==value['failures']==0
    events=[json.loads(line) for line in r.events.read_text().splitlines()]
    assert len([x for x in events if x['event']=='closed'])==2
