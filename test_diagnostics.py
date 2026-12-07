"""Private, TEST-run-only diagnostics. Never stores SQL or connection parameters."""
import json
import os
from pathlib import Path
import re
import tempfile
import time
import threading
from functools import wraps
from datetime import datetime, timezone

CURRENT = None
CATEGORIES = ('connection refused','timeout expired','too many clients','remaining connection slots',
              'password authentication failed','certificate verify failed','could not translate host name',
              'server closed','connection reset')


def safe(error):
    return {'type': type(error).__name__, 'sqlstate': getattr(error,'sqlstate',None),
            'categories': [v for v in CATEGORIES if v in str(error).lower()]}


def state(conn):
    try: return conn.info.transaction_status.name
    except Exception: return 'UNKNOWN'


def synchronized(method):
    @wraps(method)
    def call(self,*args,**kwargs):
        with self.lock:return method(self,*args,**kwargs)
    return call


class Recorder:
    def __init__(self, directory=None):
        self.lock=threading.RLock()
        self.directory=Path(directory or tempfile.mkdtemp(prefix='phishsense-db-run-'))
        self.directory.mkdir(mode=0o700,parents=True,exist_ok=True)
        self.directory.chmod(0o700)
        self.phase='preflight'; self.node=None
        self.attempts=self.successes=self.failures=self.active=self.high_water=0
        self.schemas={}; self.cleanup='unverified'; self.refused=False
        self.events=self.directory/'connections.jsonl'
        fd=os.open(str(self.events),os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
        os.close(fd)
        self.save()

    @synchronized
    def event(self,kind,**values):
        with self.events.open('a') as f:
            f.write(json.dumps(dict(timestamp=datetime.now(timezone.utc).isoformat(),
                monotonic=time.monotonic(),event=kind,phase=self.phase,node=self.node,
                active=self.active,high_water=self.high_water,**values))+'\n')

    @synchronized
    def save(self):
        destination=self.directory/'manifest.json'; temporary=self.directory/'manifest.tmp'
        data=dict(cleanup=self.cleanup,schemas=self.schemas,attempts=self.attempts,
                  successes=self.successes,failures=self.failures,active=self.active,
                  high_water=self.high_water,refused=self.refused)
        fd=os.open(str(temporary),os.O_CREAT|os.O_TRUNC|os.O_WRONLY,0o600)
        with os.fdopen(fd,'w') as f:json.dump(data,f,indent=2)
        os.replace(str(temporary),str(destination))

    @synchronized
    def schema(self,name,status):
        if not re.fullmatch(r'phishsense_test_[0-9a-f]{32}',name):
            raise ValueError('Only owned generated test names may be recorded')
        self.schemas[name]=status; self.save()

    def connect(self,original,*args,**kwargs):
        with self.lock:
            self.attempts+=1; ident=self.attempts; started=time.monotonic()
            self.event('attempt',attempt=ident); self.save()
        # Never serialize native network connections: concurrency tests must race.
        try:conn=original(*args,**kwargs)
        except BaseException as error:
            with self.lock:
                self.failures+=1; detail=safe(error)
                self.refused |= 'connection refused' in detail['categories']
                self.event('connect_failed',attempt=ident,latency=time.monotonic()-started,**detail)
                self.save()
            raise
        with self.lock:
            self.successes+=1;self.active+=1;self.high_water=max(self.high_water,self.active)
            self.event('connected',attempt=ident,latency=time.monotonic()-started,transaction=state(conn))
            self.save()
        return TrackedConnection(conn,self,ident,time.monotonic())


class TrackedConnection:
    def __init__(self,conn,recorder,ident,started):
        self._conn=conn;self._recorder=recorder;self._ident=ident
        self._started=started;self._recorded=False
    def __getattr__(self,name):return getattr(self._conn,name)
    def __enter__(self):self._conn.__enter__();return self
    def _closed(self,transaction):
        with self._recorder.lock:
            if self._recorded or not self._conn.closed:return
            self._recorded=True;self._recorder.active-=1
            self._recorder.event('closed',attempt=self._ident,lifetime=time.monotonic()-self._started,
                                 transaction=transaction)
            self._recorder.save()
    def close(self):
        before=state(self._conn)
        try:return self._conn.close()
        finally:self._closed(before)
    def __exit__(self,*args):
        before=state(self._conn)
        try:return self._conn.__exit__(*args)
        finally:self._closed(before)


def schema_event(name,status):
    if CURRENT is not None:CURRENT.schema(name,status)


def scoped_connection(factory,namespace):
    from psycopg import sql
    conn=factory()
    try:
        conn.execute(sql.SQL('SET search_path TO {}').format(sql.Identifier(namespace)))
        return conn
    except BaseException:
        try:conn.close()
        except Exception:pass  # Preserve the original schema-selection failure.
        raise


def inventory_result(recorder,prior,after):
    """Report ownership only. Never drops objects, including unknown leftovers."""
    owned=set(recorder.schemas)
    recorder.cleanup=('confirmed' if not (owned & after) and prior.issubset(after)
                      and not (after-prior-owned) else 'incomplete')
    for name in owned:
        recorder.schemas[name]='remaining' if name in after else 'confirmed_absent'
    recorder.event('inventory',owned_remaining=len(owned & after),
                   unidentified_new=len(after-prior-owned),preexisting_preserved=prior.issubset(after))
    recorder.save()
