"""Prueba del proxy local con un servicio de prueba; no valida Valhalla real."""
from pathlib import Path
import sys,tempfile,threading,urllib.request,urllib.error,json
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.serve import create_server
class LocalEngine(BaseHTTPRequestHandler):
 def do_GET(self):
  raw=json.dumps({'path':self.path,'code':'Ok','routes':[]}).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(raw)
with tempfile.TemporaryDirectory() as td:
 engine=ThreadingHTTPServer(('127.0.0.1',0),LocalEngine);threading.Thread(target=engine.serve_forever,daemon=True).start()
 server=create_server(0,Path(td)/'test.sqlite3');server.valhalla_port=engine.server_port;threading.Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
 def get(path):
  try:
   with urllib.request.urlopen(base+path,timeout=4) as r:return r.status,json.loads(r.read())
  except urllib.error.HTTPError as e:return e.code,None
 status,result=get('/api/v13/valhalla/route?json=%7B%7D');assert status==200 and result['path']=='/route?json=%7B%7D',status
 assert get('/api/v13/valhalla/other?json=%7B%7D')[0]==403
 assert get('/api/v13/valhalla/route?url=https://example.com')[0]==400
 server.shutdown();engine.shutdown();server.server_close();engine.server_close();print('PASS: proxy loopback y rutas permitidas; motor simulado solo para probar transporte HTTP.')
