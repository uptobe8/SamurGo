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
    profile={'height':2.8,'width':2.2,'length':6,'weight':3.5,'axle_load':2,'axle_count':2}
    ui={'voice':False,'mode':'main','history':False}
    for key,value in [('vehicle-v09',profile),('ui-v09',ui),('vehicle-v09',{})]:
        assert req('/api/preferences','POST',{'key':key,'value':value})[0]==201
        assert json.loads(req('/api/preferences?key='+key)[1])['value']==value
    assert req('/api/preferences','POST',{'key':'ui-v09','value':{'voice':True,'mode':'bad','history':False}})[0]==400
    print('PASS: persistencia SQLite de vehículo, ajustes y eliminación de configuración')
    server.shutdown();server.server_close()
