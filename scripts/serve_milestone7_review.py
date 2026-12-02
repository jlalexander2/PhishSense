"""Temporary M7 synthetic browser review; local corpus and TEST only.

No production query, no existing-account copy, no extra/admin routes. Ctrl-C
removes only this run's generated review schema. Credentials stay outside Git.
"""
import argparse
import json
import logging
import os
from pathlib import Path
import secrets
import sys
import tempfile
import uuid
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from database import get_db_connection
from validation_support import require_test_target,supabase_project
from scenario_review import seed_review
import psycopg
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict
from werkzeug.security import generate_password_hash
from werkzeug.serving import make_server


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=5009)
    args=parser.parse_args()
    if not 1024<=args.port<=65535:raise ValueError('Use an unprivileged local port')
    target=require_test_target();identity=supabase_project(target)
    expected=conninfo_to_dict(target);original=psycopg.connect
    def guarded(conninfo='',**kwargs):
        if supabase_project(conninfo)!=identity:raise ValueError('Non-test connection blocked')
        params=conninfo_to_dict(conninfo)
        if any(params.get(k,'5432' if k=='port' else '')!=expected.get(k,'5432' if k=='port' else '') for k in ('host','user','dbname','port')):
            raise ValueError('Test routing mismatch')
        if any(k in kwargs for k in ('host','hostaddr','user','dbname','port','service')):
            raise ValueError('Routing override blocked')
        return original(conninfo,**kwargs)
    namespace='phishsense_review_'+uuid.uuid4().hex
    with patch.object(psycopg,'connect',guarded),patch.dict(os.environ,{'DATABASE_URL':target,'PHISHSENSE_SECRET_KEY':secrets.token_hex(32)}):
        with get_db_connection() as owner:
            owner.execute('SET TRANSACTION READ ONLY')
            if not owner.pgconn.ssl_in_use:raise ValueError('Verified TLS required')
            owner.commit()
            output=Path(tempfile.mkdtemp(prefix='phishsense-m7-review-'))
            (output/'state.json').write_text(json.dumps(dict(schema=namespace,port=args.port,rules='gamification-v1')))
            created=False;server=None
            def connect():
                c=get_db_connection()
                try:
                    c.execute(sql.SQL('SET search_path TO {}').format(sql.Identifier(namespace)))
                    return c
                except Exception:c.close();raise
            try:
                owner.execute(sql.SQL('CREATE SCHEMA {}').format(sql.Identifier(namespace)));owner.commit();created=True
                with connect() as c:
                    c.execute((ROOT/'schema.sql').read_text())
                    fields=('sender_name','sender_email','subject','email_body','is_phishing','difficulty_level','explanation','phishing_intent','phishing_technique','target_category','source_id','training_context','learning_objectives','matched_pair_id','introduced_in_version')
                    source=[json.loads(line) for line in (ROOT/'data/scenarios_approved_for_prototype.jsonl').read_text().splitlines() if line.strip()]
                    rows=[dict(scenario_id=101+i,**{k:r.get(k) for k in fields}) for i,r in enumerate(source)]
                    if seed_review(c,rows)!=27:raise ValueError('Incomplete review inventory')
                    password=secrets.token_urlsafe(24)
                    for name,group in (('m7_adaptive','experimental'),('m7_control','control')):
                        c.execute('INSERT INTO users(username,email,password_hash,study_group) VALUES (%s,%s,%s,%s)',
                            (name,name+'@example.invalid',generate_password_hash(password,method='pbkdf2:sha256'),group))
                import app as application
                application.get_db_connection=connect
                application.app.secret_key=secrets.token_hex(32)
                application.app.config.update(SESSION_COOKIE_NAME='phishsense_m7_review_'+str(args.port),SESSION_COOKIE_SECURE=False)
                application.app.logger.disabled=True
                logging.getLogger('werkzeug').setLevel(logging.CRITICAL)
                credentials=output/'accounts.txt'
                fd=os.open(str(credentials),os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
                with os.fdopen(fd,'w') as f:
                    f.write(f'Login: http://127.0.0.1:{args.port}/login\nExperimental: m7_adaptive@example.invalid\nControl: m7_control@example.invalid\nPassword for both: '+password+'\nDisposable synthetic review only.\n')
                server=make_server('127.0.0.1',args.port,application.app,threaded=False)
                print(f'M7 synthetic browser review: http://127.0.0.1:{args.port}/login',flush=True)
                print('Private synthetic account details:',credentials,flush=True)
                print('No production access. Ctrl-C removes only this temporary schema.',flush=True)
                server.serve_forever()
            finally:
                if server:server.server_close()
                if created:
                    owner.execute(sql.SQL('DROP SCHEMA {} CASCADE').format(sql.Identifier(namespace)));owner.commit()
                    (output/'cleanup.txt').write_text('Own temporary schema removed. No other schemas changed.\n')


if __name__=='__main__':
    try:main()
    except KeyboardInterrupt:pass
    except Exception as error:
        print('M7 review stopped; error type:',type(error).__name__,flush=True)
        print('Private details withheld. No retry. Inspect this run state if cleanup was interrupted.',flush=True)
        raise SystemExit(1)
