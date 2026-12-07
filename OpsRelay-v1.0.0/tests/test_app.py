from fastapi.testclient import TestClient
from app.main import create_app

def test_workflow(tmp_path, monkeypatch):
    monkeypatch.setenv('OPSRELAY_DEMO','0')
    path=tmp_path/'test.db'
    with TestClient(create_app(path)) as c:
        assert c.get('/').status_code==200
        assert c.get('/api/summary').json()['active']==0
        r=c.post('/api/incidents',json={'title':'Test incident','service':'DNS','severity':'critical','next_action':'Check logs'})
        assert r.status_code==201
        i=r.json()['id']
        assert c.get('/api/incidents',params={'severity':'critical'}).json()[0]['id']==i
        assert c.post(f'/api/incidents/{i}/notes',json={'body':'Synthetic note'}).status_code==201
        assert c.get(f'/api/incidents/{i}/notes').json()[0]['body']=='Synthetic note'
        assert 'Synthetic note' in c.get('/api/handover').text
        assert c.patch(f'/api/incidents/{i}',json={'status':'resolved'}).status_code==200
        assert 'Test incident' not in c.get('/api/handover').text
        assert c.get('/api/summary').json()['resolved']==1
        assert c.patch('/api/incidents/999',json={'status':'resolved'}).status_code==404
        assert c.post('/api/incidents',json={'title':' ','service':'DNS'}).status_code==422
        assert c.get('/api/incidents?severity=unknown').status_code==422
    with TestClient(create_app(path)) as c:
        assert c.get('/api/summary').json()['resolved']==1

def test_demo_is_seeded_once(tmp_path, monkeypatch):
    monkeypatch.setenv('OPSRELAY_DEMO','1')
    path=tmp_path/'demo.db'
    for _ in range(2):
        with TestClient(create_app(path)) as c:
            assert len(c.get('/api/incidents').json())==3
