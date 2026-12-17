"""Pruebas de API SQLite real; servidor efímero y BD temporal."""
import json, tempfile, time, threading, urllib.request, urllib.error, sys, sqlite3
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.serve import create_server
with tempfile.TemporaryDirectory() as td:
    db=Path(td)/'test.sqlite3';server=create_server(0,db);threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
    def req(path,method='GET',data=None,headers=None):
        h=headers or {};raw=None
        if data is not None:h={**h,'Content-Type':'application/json'};raw=json.dumps(data).encode()
        try:
            with urllib.request.urlopen(urllib.request.Request(base+path,data=raw,headers=h,method=method),timeout=5) as r:return r.status,r.read()
        except urllib.error.HTTPError as e:return e.code,e.read()
    assert req('/index.html')[0]==200
    assert json.loads(req('/api/health')[1])['storage']=='SQLite'
    assert json.loads(req('/api/positions')[1])['positions']==[]
    f={'latitude':40.4168,'longitude':-3.7038,'accuracy':7,'timestamp':int(time.time()*1000),'source':'web','speed':5,'heading':90}
    assert req('/api/positions','POST',f)[0]==201
    assert req('/api/positions','POST',f)[0]==201
    rows=json.loads(req('/api/positions')[1])['positions'];assert len(rows)==1 and rows[0]['latitude']==f['latitude'];print('PASS: SQLite real, inserción, lectura y desduplicación')
    assert req('/api/positions','POST',{**f,'latitude':900})[0]==400
    assert req('/api/positions','POST',{**f,'timestamp':f['timestamp']-60000})[0]==400
    assert req('/api/positions','POST',{**f,'accuracy':150})[0]==400
    assert req('/api/positions','POST',f,{'Origin':'https://example.com'})[0]==403
    assert req('/db/samur.sqlite3')[0]==403
    print('PASS: posiciones inválidas, antiguas y de baja precisión rechazadas; origen externo y fichero privado bloqueados')
    with sqlite3.connect(db) as c:c.execute("UPDATE positions SET timestamp=?",(f['timestamp']-86400001,))
    assert json.loads(req('/api/positions')[1])['positions']==[]
    assert req('/api/positions','POST',f)[0]==201
    assert req('/api/positions','DELETE')[0]==200
    assert json.loads(req('/api/positions')[1])['positions']==[]
    print('PASS: retención y borrado real de registros')
    server.shutdown();server.server_close()
