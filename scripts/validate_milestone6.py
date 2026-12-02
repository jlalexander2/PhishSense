"""Credential-safe TEST-only validation with private diagnostics; never retries.

Use --inventory-only for independent read-only target/schema verification.
Other arguments are explicit pytest targets. No production hashes are queried.
"""
import os
import sys
import socket
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import database
import psycopg
import pytest
import test_diagnostics as diagnostics
from validation_support import require_test_target,supabase_project
from psycopg.conninfo import conninfo_to_dict
safe=diagnostics.safe


class Evidence:
    def __init__(self,recorder):self.recorder=recorder
    def pytest_runtest_logstart(self,nodeid,location):self.recorder.node=nodeid
    def pytest_runtest_setup(self,item):self.recorder.phase='setup'
    def pytest_runtest_call(self,item):self.recorder.phase='call'
    def pytest_runtest_teardown(self,item,nextitem):self.recorder.phase='teardown'
    def pytest_exception_interact(self,node,call,report):
        detail=safe(call.excinfo.value)
        self.recorder.event('test_failure',**detail)
        self.recorder.refused |= 'connection refused' in detail['categories']
        self.recorder.save()
        print('Safe failure:',node.nodeid,report.when,detail,flush=True)
    def pytest_runtest_logreport(self,report):
        self.recorder.event('test_report',outcome=report.outcome,test_phase=report.when)


def inventory():
    with database.get_db_connection() as c:
        c.execute('SET TRANSACTION READ ONLY')
        if not c.pgconn.ssl_in_use:raise ValueError('Verified TLS required')
        names={r['schema_name'] for r in c.execute("""SELECT schema_name FROM information_schema.schemata
            WHERE schema_name LIKE 'phishsense_test_%' OR schema_name LIKE 'phishsense_review_%'""")}
        activity=c.execute('SELECT count(*) AS n FROM pg_stat_activity').fetchone()['n']
    return names,activity


def main():
    previous_recorder=diagnostics.CURRENT
    recorder=diagnostics.Recorder()
    print('Private TEST diagnostic directory:',recorder.directory,flush=True)
    prior=None;code=1;inventory_only='--inventory-only' in sys.argv
    try:
        test=require_test_target();target=conninfo_to_dict(test);reference=supabase_project(test)
        addresses={x[4][0] for x in socket.getaddrinfo(target['host'],target.get('port','5432'),type=socket.SOCK_STREAM)}
        original=psycopg.connect
        def guarded(conninfo='',**kwargs):
            params=conninfo_to_dict(conninfo)
            if supabase_project(conninfo)!=reference:raise ValueError('Non-test connection blocked')
            if any(params.get(k,'5432' if k=='port' else '')!=target.get(k,'5432' if k=='port' else '') for k in ('host','user','dbname','port')):
                raise ValueError('Test routing mismatch')
            if any(k in kwargs for k in ('host','hostaddr','user','dbname','port','service')):
                raise ValueError('Routing override blocked')
            return recorder.connect(original,conninfo,**kwargs)
        diagnostics.CURRENT=recorder
        def test_inventory():
            with patch.dict(os.environ,{'DATABASE_URL':test}):return inventory()
        with patch.object(psycopg,'connect',guarded):
            try:
                prior,activity=test_inventory()
                # Private only: preexisting names are observations, never ownership claims.
                recorder.event('preflight_inventory',preexisting_names=sorted(prior),backend_activity=activity)
                print('Distinct TEST authenticated with verified TLS; DNS addresses:',len(addresses),
                      'backend activity:',activity,'preexisting temporary namespaces:',len(prior),flush=True)
                print('Preexisting namespaces are not owned by this run and will not be removed.',flush=True)
                if inventory_only:code=0
                elif any(name.startswith('phishsense_test_') for name in prior):
                    print('Tests stopped: preexisting automated namespaces require independent ownership review.',flush=True)
                else:
                    code=int(pytest.main(['-q','--tb=no','-x',*sys.argv[1:]],plugins=[Evidence(recorder)]))
            finally:
                recorder.phase='final_inventory';recorder.node=None
                if prior is not None and not recorder.refused:
                    try:
                        after,_=test_inventory()
                        diagnostics.inventory_result(recorder,prior,after)
                    except Exception as error:
                        recorder.event('inventory_unverified',**safe(error));recorder.save()
                        code=code or 1
                else:
                    recorder.event('inventory_unverified',reason='no_preflight_or_connection_refusal_no_retry')
                if recorder.cleanup!='confirmed':code=code or 1
    except Exception as error:
        recorder.event('runner_stopped',**safe(error));code=1
        print('Validation stopped without retry:',safe(error),flush=True)
    finally:
        diagnostics.CURRENT=previous_recorder;recorder.save()
        print('Connection counts:',dict(attempts=recorder.attempts,successful=recorder.successes,
              unsuccessful=recorder.failures,active=recorder.active,high_water=recorder.high_water),flush=True)
        print('Cleanup verification:',recorder.cleanup,flush=True)
    return code


if __name__=='__main__':raise SystemExit(main())
