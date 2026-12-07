from pathlib import Path
from datetime import datetime, timezone
from contextlib import contextmanager, asynccontextmanager
import os, sqlite3, json
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import Literal

ROOT = Path(__file__).resolve().parents[1]
SEVERITIES = ('critical','high','medium','low')
STATUSES = ('open','investigating','monitoring','resolved')

def now(): return datetime.now(timezone.utc).isoformat(timespec='seconds')

def create_app(db_path=None):
    path = Path(db_path or os.environ.get('OPSRELAY_DB', ROOT / 'data' / 'opsrelay.db'))
    path.parent.mkdir(parents=True, exist_ok=True)
    @contextmanager
    def db():
        c=sqlite3.connect(path, timeout=10); c.row_factory=sqlite3.Row
        c.execute('PRAGMA foreign_keys=ON')
        try:
            with c: yield c
        finally: c.close()
    def initialize():
        with db() as c:
            c.executescript('''CREATE TABLE IF NOT EXISTS incidents(id INTEGER PRIMARY KEY, title TEXT NOT NULL, service TEXT NOT NULL, severity TEXT NOT NULL, status TEXT NOT NULL, owner TEXT NOT NULL, next_action TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL); CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY, incident_id INTEGER NOT NULL REFERENCES incidents(id), body TEXT NOT NULL, created_at TEXT NOT NULL); CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT NOT NULL);''')
            if not c.execute("SELECT 1 FROM meta WHERE key='seeded'").fetchone():
                t=now()
                if os.environ.get('OPSRELAY_DEMO','1')=='1':
                    c.executemany('INSERT INTO incidents(title,service,severity,status,owner,next_action,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?)',[( 'Intermittent DNS latency','DNS','high','investigating','Demo operator','Compare latency across resolvers',t,t),('Backup verification pending','Backup','medium','open','Unassigned','Confirm latest backup restore test',t,t),('Dashboard alerts normalized','Monitoring','low','resolved','Demo operator','No further action',t,t)])
                c.execute("INSERT INTO meta VALUES('seeded','1')")
    @asynccontextmanager
    async def lifespan(app):
        initialize(); yield
    app=FastAPI(title='OpsRelay',version='1.0.0',lifespan=lifespan)
    app.mount('/static',StaticFiles(directory=ROOT/'static'),name='static')
    def fetch(c,i):
        row=c.execute('SELECT * FROM incidents WHERE id=?',(i,)).fetchone()
        if not row: raise HTTPException(404,'Incident not found')
        return dict(row)
    @app.get('/')
    def home(): return FileResponse(ROOT/'static'/'index.html')
    @app.get('/api/incidents')
    def list_incidents(status: str|None=None, severity: str|None=None, q: str=Query('',max_length=150)):
        filters=[]; args=[]
        if status:
            if status not in STATUSES: raise HTTPException(422,'Invalid status')
            filters.append('status=?'); args.append(status)
        if severity:
            if severity not in SEVERITIES: raise HTTPException(422,'Invalid severity')
            filters.append('severity=?'); args.append(severity)
        if q:
            filters.append('(instr(lower(title),lower(?))>0 OR instr(lower(service),lower(?))>0 OR instr(lower(owner),lower(?))>0)'); args += [q]*3
        with db() as c: return [dict(r) for r in c.execute('SELECT * FROM incidents'+(' WHERE '+' AND '.join(filters) if filters else '')+' ORDER BY CASE severity WHEN \'critical\' THEN 0 WHEN \'high\' THEN 1 WHEN \'medium\' THEN 2 ELSE 3 END, updated_at DESC,id DESC',args)]
    @app.post('/api/incidents',status_code=201)
    def create(item: IncidentCreate):
        t=now()
        with db() as c:
            cur=c.execute('INSERT INTO incidents(title,service,severity,status,owner,next_action,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?)',(item.title.strip(),item.service.strip(),item.severity,'open',item.owner.strip(),item.next_action.strip(),t,t)); return fetch(c,cur.lastrowid)
    @app.patch('/api/incidents/{i}')
    def update(i:int,item:IncidentUpdate):
        fields=item.model_dump(exclude_none=True)
        with db() as c:
            fetch(c,i)
            if fields:
                fields['updated_at']=now(); c.execute('UPDATE incidents SET '+','.join(k+'=?' for k in fields)+' WHERE id=?',(*fields.values(),i))
            return fetch(c,i)
    @app.get('/api/incidents/{i}/notes')
    def notes(i:int):
        with db() as c:
            fetch(c,i); return [dict(r) for r in c.execute('SELECT * FROM notes WHERE incident_id=? ORDER BY id DESC',(i,))]
    @app.post('/api/incidents/{i}/notes',status_code=201)
    def add_note(i:int,item:Note):
        with db() as c:
            fetch(c,i); t=now(); cur=c.execute('INSERT INTO notes(incident_id,body,created_at) VALUES(?,?,?)',(i,item.body.strip(),t)); c.execute('UPDATE incidents SET updated_at=? WHERE id=?',(t,i)); return dict(c.execute('SELECT * FROM notes WHERE id=?',(cur.lastrowid,)).fetchone())
    @app.get('/api/summary')
    def summary():
        with db() as c:
            rows=[dict(r) for r in c.execute('SELECT severity,status FROM incidents')]
        active=[r for r in rows if r['status']!='resolved']; return {'active':len(active),'critical':sum(r['severity']=='critical' for r in active),'monitoring':sum(r['status']=='monitoring' for r in active),'resolved':sum(r['status']=='resolved' for r in rows)}
    @app.get('/api/handover',response_class=PlainTextResponse)
    def handover():
        with db() as c:
            lines=['# OpsRelay — Shift handover',f'Generated: {now()}','', '## Outstanding incidents','']
            rows=c.execute("SELECT * FROM incidents WHERE status!='resolved' ORDER BY CASE severity WHEN 'critical' THEN 0 WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END,id").fetchall()
            if not rows: lines.append('No outstanding incidents.')
            for r in rows:
                lines += [f"### INC-{r['id']:04d} | {r['title']}",f"- Severity: {r['severity']} | Status: {r['status']}",f"- Service: {r['service']} | Owner: {r['owner']}",f"- Next action: {r['next_action'] or 'Not specified'}"]
                notes=c.execute('SELECT body,created_at FROM notes WHERE incident_id=? ORDER BY id DESC LIMIT 3',(r['id'],)).fetchall()
                for n in notes: lines.append(f"- Note ({n['created_at']}): {n['body']}")
                lines.append('')
            return PlainTextResponse('\n'.join(lines),headers={'Content-Disposition':'attachment; filename="shift-handover.md"'})
    return app

class IncidentCreate(BaseModel):
    title:str=Field(min_length=1,max_length=120,pattern=r'\S')
    service:str=Field(min_length=1,max_length=60,pattern=r'\S')
    severity:Literal['critical','high','medium','low']='medium'
    owner:str=Field(default='Unassigned',max_length=80)
    next_action:str=Field(default='',max_length=1000)
class IncidentUpdate(BaseModel):
    status:Literal['open','investigating','monitoring','resolved']|None=None
    severity:Literal['critical','high','medium','low']|None=None
    owner:str|None=Field(default=None,max_length=80)
    next_action:str|None=Field(default=None,max_length=1000)
class Note(BaseModel):
    body:str=Field(min_length=1,max_length=2000,pattern=r'\S')
app=create_app()
