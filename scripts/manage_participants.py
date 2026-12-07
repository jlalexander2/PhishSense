"""Milestone 8 researcher CLI. Disposable TEST only; no production fallback.

prepare creates a fresh local-corpus review namespace. enroll creates a new
pseudonymous account with explicit group. cleanup removes only the owned schema.
No web enrollment endpoint, arbitrary-account reassignment or reporting export.
"""
import argparse
import json
import os
import re
import stat
from pathlib import Path
import secrets
import sys
import tempfile
import uuid
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import database
import participants
import psycopg
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict
from validation_support import require_test_target,supabase_project
from scenario_review import seed_review


def read_review_state(path,identity):
    path=path.expanduser()
    folder=path.parent.stat()
    if folder.st_uid!=os.getuid() or folder.st_mode & 0o077:
        raise ValueError('Owner-only state directory required')
    fd=os.open(str(path),os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    try:
        info=os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_uid!=os.getuid() or info.st_mode & 0o077 or info.st_size>8192:
            raise ValueError('Bounded owner-only state file required')
        with os.fdopen(fd) as handle:
            fd=None  # The file object now owns descriptor cleanup, including JSON errors.
            value=json.load(handle)
    finally:
        if fd is not None:os.close(fd)
    if not isinstance(value,dict) or value.get('project')!=identity or not re.fullmatch(r'phishsense_review_[0-9a-f]{32}',str(value.get('schema',''))) or not re.fullmatch(r'[0-9a-f]{64}',str(value.get('ownership',''))):
        raise ValueError('Invalid TEST review state')
    return path.resolve(),value


def verify_schema_ownership(conn,state):
    marker=conn.execute("SELECT obj_description(oid,'pg_namespace') AS owner FROM pg_namespace WHERE nspname=%s",(state['schema'],)).fetchone()
    if not marker or not secrets.compare_digest(marker['owner'] or '',state['ownership']):
        raise ValueError('Schema ownership not verified')


def write_credentials(path,record,password):
    if not participants.valid_participant_username(record['participant_username']):
        raise ValueError('Invalid participant identity')
    directory=path.parent.stat()
    if directory.st_uid!=os.getuid() or directory.st_mode & 0o077:
        raise ValueError('Owner-only credential directory required')
    fd=os.open(str(path),os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_WRONLY,0o600)
    with os.fdopen(fd,'w') as f:
        f.write('Disposable TEST account; use only after CLI reports commit success.\nUsername: '+record['participant_username']+'\nLogin email: '+record['email']+'\nGroup: '+record['study_group']+'\nPassword: '+password+'\n')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('prepare','enroll','serve','cleanup'))
    parser.add_argument('--state',type=Path)
    parser.add_argument('--group',choices=participants.RESEARCH_GROUPS)
    parser.add_argument('--port',type=int,default=5010)
    args=parser.parse_args()
    if not 1024<=args.port<=65535:parser.error('Use an unprivileged local port')
    if args.action!='prepare' and args.state is None:parser.error('--state is required')
    if args.action=='enroll' and args.group is None:parser.error('--group is required')
    target=require_test_target();expected=conninfo_to_dict(target);identity=supabase_project(target)
    if args.action!='prepare':state_path,state=read_review_state(args.state,identity)
    original=psycopg.connect
    def guarded(conninfo='',**kwargs):
        actual=conninfo_to_dict(conninfo)
        if supabase_project(conninfo)!=identity or any(actual.get(k,'5432' if k=='port' else '')!=expected.get(k,'5432' if k=='port' else '') for k in ('host','user','dbname','port')):
            raise ValueError('Non-test target blocked')
        if any(k in kwargs for k in ('host','hostaddr','user','dbname','port','service')):
            raise ValueError('Routing override blocked')
        return original(conninfo,**kwargs)
    with patch.object(psycopg,'connect',guarded),patch.dict(os.environ,{'DATABASE_URL':target}):
        with database.get_db_connection() as conn:
            if not conn.pgconn.ssl_in_use:raise ValueError('Verified TLS required')
            if args.action=='prepare':
                folder=Path(tempfile.mkdtemp(prefix='phishsense-m8-review-'))
                namespace='phishsense_review_'+uuid.uuid4().hex
                ownership=secrets.token_hex(32)
                state=dict(schema=namespace,ownership=ownership,project=identity)
                state_path=folder/'state.json'
                fd=os.open(str(state_path),os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
                with os.fdopen(fd,'w') as f:json.dump(state,f)
                conn.execute(sql.SQL('CREATE SCHEMA {}').format(sql.Identifier(namespace)))
                conn.execute(sql.SQL('COMMENT ON SCHEMA {} IS {}').format(sql.Identifier(namespace),sql.Literal(ownership)))
                conn.execute(sql.SQL('SET search_path TO {}').format(sql.Identifier(namespace)))
                conn.execute((ROOT/'schema.sql').read_text())
                fields=('sender_name','sender_email','subject','email_body','is_phishing','difficulty_level','explanation','phishing_intent','phishing_technique','target_category','source_id','training_context','learning_objectives','matched_pair_id','introduced_in_version')
                source=[json.loads(x) for x in (ROOT/'data/scenarios_approved_for_prototype.jsonl').read_text().splitlines() if x.strip()]
                rows=[dict(scenario_id=101+i,**{k:r.get(k) for k in fields}) for i,r in enumerate(source)]
                if seed_review(conn,rows)!=27:raise ValueError('Incomplete local corpus')
            else:
                namespace=state['schema']
                verify_schema_ownership(conn,state)
                conn.execute(sql.SQL('SET search_path TO {}').format(sql.Identifier(namespace)))
                if args.action=='cleanup':
                    conn.execute(sql.SQL('DROP SCHEMA {} CASCADE').format(sql.Identifier(namespace)))
                elif args.action=='serve':
                    from test_diagnostics import scoped_connection
                    from werkzeug.serving import make_server
                    import logging
                    import app as application
                    conn.commit()
                    application.get_db_connection=lambda:scoped_connection(database.get_db_connection,namespace)
                    application.app.secret_key=secrets.token_hex(32)
                    application.app.config.update(SESSION_COOKIE_NAME='phishsense_m8_review_'+str(args.port),SESSION_COOKIE_SECURE=False)
                    application.app.logger.disabled=True
                    logging.getLogger('werkzeug').setLevel(logging.CRITICAL)
                    server=make_server('127.0.0.1',args.port,application.app,threaded=False)
                    print(f'Synthetic participant review: http://127.0.0.1:{args.port}/login',flush=True)
                    print('Ctrl-C stops this server; use the explicit cleanup command afterward.',flush=True)
                    try:server.serve_forever()
                    except KeyboardInterrupt:pass
                    finally:server.server_close()
                else:
                    password=secrets.token_urlsafe(24)
                    record=participants.enroll(conn,args.group,password)
                    credentials=state_path.parent/(record['participant_username']+'.txt')
                    write_credentials(credentials,record,password)
        # Only print successful result after transaction context commits/closes.
        if args.action=='prepare':print('Prepared isolated TEST corpus. Private state:',state_path)
        elif args.action=='enroll':print('Enrollment committed. Private synthetic credentials:',credentials)
        elif args.action=='serve':print('Review server stopped. Owned schema retained until explicit cleanup.')
        else:
            (state_path.parent/'cleanup.txt').write_text('Owned TEST schema removed. No other schema changed.\n')
            print('Owned TEST review schema cleanup committed.')


if __name__=='__main__':
    try:main()
    except Exception as error:
        print('Participant operation stopped without retry:',type(error).__name__)
        print('Private details withheld. Preserve the state directory; verify commit/cleanup before another operation.')
        raise SystemExit(1)
