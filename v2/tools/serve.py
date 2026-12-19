#!/usr/bin/env python3
"""Servidor de desarrollo local + SQLite, sin paquetes ni exposición en red."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import argparse, json, sqlite3, math, time, urllib.parse, urllib.request, urllib.error
ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/'db'/'samur.sqlite3'
FIELDS=('id','latitude','longitude','accuracy','altitude','altitudeAccuracy','speed','heading','timestamp','source','quality')
AGE=86400000; MAX=2000

def connect(path=DB):
    c=sqlite3.connect(path,timeout=10);c.row_factory=sqlite3.Row;return c

def initialize(path=DB):
    with connect(path) as c:c.executescript((ROOT/'db'/'schema.sql').read_text())

def prune(c):
    c.execute('DELETE FROM positions WHERE timestamp < ?', (int(time.time()*1000)-AGE,))
    c.execute('DELETE FROM positions WHERE id IN (SELECT id FROM positions ORDER BY timestamp DESC, id DESC LIMIT -1 OFFSET ?)',(MAX,))

def validate(d):
    if not isinstance(d,dict):raise ValueError('Objeto no válido')
    def num(key,lo,hi,optional=False):
        x=d.get(key)
        if optional and x is None:return None
        if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or not lo<=x<=hi:raise ValueError('Valor no válido: '+key)
        return x
    lat=num('latitude',-90,90);lon=num('longitude',-180,180);accuracy=num('accuracy',0,100)
    t=num('timestamp',int(time.time()*1000)-30000,int(time.time()*1000)+2000);t=int(t)
    source=d.get('source');
    if source not in ('web','native'):raise ValueError('Origen no válido')
    return (f'{t}:{lat}:{lon}',lat,lon,accuracy,num('altitude',-12000,100000,True),num('altitudeAccuracy',0,100000,True),num('speed',0,200,True),num('heading',0,360,True),t,source,'good' if accuracy<=30 else 'medium')

class Handler(SimpleHTTPRequestHandler):
    def local(self):
        port=self.server.server_port;host=self.headers.get('Host','');origin=self.headers.get('Origin');allowed={f'localhost:{port}',f'127.0.0.1:{port}'}
        return host in allowed and (not origin or origin in {f'http://{h}' for h in allowed})
    def end_headers(self):
        self.send_header('Permissions-Policy','geolocation=(self)');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Referrer-Policy','no-referrer');super().end_headers()
    def list_directory(self,path):self.send_error(403);return None
    def reply(self,status,data):
        raw=json.dumps(data,ensure_ascii=False,allow_nan=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(raw)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(raw)
    def static_allowed(self):
        path=urllib.parse.unquote(urllib.parse.urlsplit(self.path).path);parts=Path(path).parts
        return '..' not in parts and (path in ('/','/index.html','/index-fuentes.html') or (len(parts)==3 and parts[1] in ('assets','css','js') and Path(parts[2]).suffix in ('.webp','.css','.js')) or (len(parts)==4 and parts[1:3]==('assets','voice') and len(parts[3])==7 and parts[3][:3].isdigit() and parts[3].endswith('.mp3')))
    def do_HEAD(self):
        if not self.local() or not self.static_allowed():self.send_error(403);return
        super().do_HEAD()
    def do_GET(self):
        if not self.local():self.reply(403,{'error':'Solo acceso local'});return
        path=urllib.parse.urlsplit(self.path).path
        if path=='/api/health':self.reply(200,{'service':'samur-local-v07','storage':'SQLite'});return
        if path=='/api/positions':
            with connect(self.server.db_path) as c:
                prune(c);rows=[dict(r) for r in c.execute('SELECT * FROM positions ORDER BY timestamp,id')]
            self.reply(200,{'positions':rows});return
        if path=='/api/preferences':
            key=urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query).get('key',[''])[0]
            if key not in ('vehicle-v07','vehicle-v09','journeys-v07','ui-v09'):self.reply(400,{'error':'Clave no válida'});return
            with connect(self.server.db_path) as c:row=c.execute('SELECT value FROM preferences WHERE key=?',(key,)).fetchone()
            self.reply(200,{'value':json.loads(row[0]) if row else None});return
        if path.startswith('/api/v13/valhalla/'):
            action=path.removeprefix('/api/v13/valhalla/')
            if action not in ('route','trace_attributes'):self.reply(403,{'error':'Operación local no autorizada'});return
            query=urllib.parse.urlsplit(self.path).query
            params=urllib.parse.parse_qs(query)
            if set(params)!={'json'} or len(params['json'])!=1 or len(query)>250000:self.reply(400,{'error':'Consulta no válida'});return
            try:
                payload=json.loads(params['json'][0]);assert isinstance(payload,dict)
            except (ValueError,AssertionError):self.reply(400,{'error':'JSON no válido'});return
            # Only the operator's loopback Valhalla service; never proxy arbitrary hosts.
            class NoRedirectLocal(urllib.request.HTTPRedirectHandler):
                def redirect_request(self,*args,**kwargs):return None
            try:
                opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirectLocal())
                url=f'http://127.0.0.1:{self.server.valhalla_port}/{action}?'+query
                with opener.open(url,timeout=12) as r:
                    body=r.read(15_000_001)
                    if len(body)>15_000_000:raise ValueError('Respuesta excesiva')
                    result=json.loads(body)
                self.reply(200,result)
            except Exception:self.reply(502,{'error':'Valhalla local no disponible; no se ha consultado un motor externo'})
            return
        if path=='/api/provider':
            # Fixed public endpoints, never a generic network proxy.
            q=urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query);url=q.get('url',[''])[0]
            u=urllib.parse.urlsplit(url);fixed={('infocar.dgt.es','/datex2/v3/dgt/SituationPublication/incidencias.xml'),('valhalla1.openstreetmap.de','/route'),('valhalla1.openstreetmap.de','/trace_attributes'),('www.cartociudad.es','/geocoder/api/geocoder/candidates'),('www.cartociudad.es','/geocoder/api/geocoder/find'),('datos.madrid.es','/dataset/208252-0-incidencias-viapublica-mapa/resource/208252-0-incidencias-viapublica-mapa/download/208252-0-incidencias-viapublica-mapa.kml'),('datos.madrid.es','/dataset/208223-0-trafico-intensidad-tramas/resource/208223-0-trafico-intensidad-tramas/download/208223-0-trafico-intensidad-tramas.kml')}
            if u.scheme!='https' or u.netloc!=u.hostname or (u.hostname,u.path) not in fixed or len(url)>250000:self.reply(400,{'error':'Proveedor no permitido'});return
            try:
                class NoRedirect(urllib.request.HTTPRedirectHandler):
                    def redirect_request(self,req,fp,code,msg,headers,newurl):
                        target=urllib.parse.urlsplit(newurl)
                        if target.scheme!='https' or target.netloc!=target.hostname or target.hostname!=u.hostname:raise urllib.error.HTTPError(newurl,403,'Redirección externa bloqueada',headers,fp)
                        return super().redirect_request(req,fp,code,msg,headers,newurl)
                opener=urllib.request.build_opener(NoRedirect())
                with opener.open(urllib.request.Request(url,headers={'User-Agent':'PersonalRoutePrototype/0.7','X-Client-Id':'personal-route-prototype-v07'}),timeout=10) as r:
                    body=r.read(15_000_001)
                    if len(body)>15_000_000:raise ValueError('Respuesta excesiva')
                    kind='application/xml' if u.hostname in ('datos.madrid.es','infocar.dgt.es') else 'application/json'
                self.send_response(200);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(body)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(body)
            except Exception:self.reply(502,{'error':'Proveedor no disponible'});
            return
        if not self.static_allowed():self.send_error(403);return
        super().do_GET()
    def do_POST(self):
        if not self.local():self.reply(403,{'error':'Operación no autorizada'});return
        if self.path=='/api/preferences':
            try:
                n=int(self.headers.get('Content-Length','0'))
                if self.headers.get_content_type()!='application/json' or not 0<n<=200000:raise ValueError('Petición no válida')
                d=json.loads(self.rfile.read(n));key=d.get('key');value=d.get('value')
                if key in ('vehicle-v07','vehicle-v09'):
                    if not isinstance(value,dict) or set(value) not in (set(),{'height','width','length','weight','axle_load','axle_count'}) or any(isinstance(v,bool) or not isinstance(v,(float,int)) or not math.isfinite(v) for v in value.values()):raise ValueError('Perfil no válido')
                elif key=='ui-v09':
                    if not isinstance(value,dict) or set(value)!={'voice','mode','history'} or type(value['voice']) is not bool or type(value['history']) is not bool or value['mode'] not in ('fast','main','simple','ambulance'):raise ValueError('Ajustes no válidos')
                elif key=='journeys-v07':
                    if not isinstance(value,list) or len(value)>200 or any(not isinstance(v,dict) or set(v)!={'date','profile','mode','distance','planned','actual','complete'} for v in value):raise ValueError('Historial no válido')
                else:raise ValueError('Clave no válida')
                raw=json.dumps(value,ensure_ascii=False,allow_nan=False)
                with connect(self.server.db_path) as c:c.execute('INSERT OR REPLACE INTO preferences(key,value) VALUES (?,?)',(key,raw))
                self.reply(201,{'ok':True})
            except (ValueError,TypeError,AttributeError):self.reply(400,{'error':'Datos no válidos'})
            return
        if self.path!='/api/positions':self.reply(403,{'error':'Operación no autorizada'});return
        try:
            if self.headers.get_content_type()!='application/json':raise ValueError('Se requiere JSON')
            n=int(self.headers.get('Content-Length','0')); 
            if not 0<n<=4096:raise ValueError('Tamaño no válido')
            data=validate(json.loads(self.rfile.read(n)))
            with connect(self.server.db_path) as c:
                c.execute('INSERT OR REPLACE INTO positions ('+','.join(FIELDS)+') VALUES ('+','.join('?'*len(FIELDS))+')',data);prune(c)
            self.reply(201,{'ok':True})
        except (ValueError,TypeError,json.JSONDecodeError) as e:self.reply(400,{'error':str(e)})
    def do_DELETE(self):
        if not self.local() or self.path!='/api/positions':self.reply(403,{'error':'Operación no autorizada'});return
        with connect(self.server.db_path) as c:c.execute('DELETE FROM positions')
        self.reply(200,{'ok':True})

def create_server(port=8080,db_path=DB):
    initialize(db_path);s=ThreadingHTTPServer(('127.0.0.1',port),lambda *a,**kw:Handler(*a,directory=str(ROOT),**kw));s.db_path=db_path;s.valhalla_port=8002;return s

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=8080);parser.add_argument('--valhalla-port',type=int,default=8002);args=parser.parse_args();server=create_server(args.port);server.valhalla_port=args.valhalla_port
    print(f'http://localhost:{args.port}/index.html — SQLite local',flush=True)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
