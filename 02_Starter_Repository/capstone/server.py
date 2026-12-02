"""Local-only browser demo. For a pilot, implement per-user auth and HTTPS."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from .core import ROOT,identity,run,feedback
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def reply(self,code,data,typ='application/json'):
        raw=json.dumps(data).encode() if typ=='application/json' else data
        self.send_response(code); self.send_header('Content-Type',typ); self.send_header('Content-Length',str(len(raw))); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(raw)
    def do_GET(self):
        if self.path=='/': self.reply(200,(ROOT/'web/index.html').read_bytes(),'text/html; charset=utf-8')
        elif self.path=='/health': self.reply(200,{'status':'ok'})
        else: self.reply(404,{'error':'Not found'})
    def do_POST(self):
        try:
            actor=identity(self.headers.get('Authorization','').removeprefix('Bearer ')); n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=16000: raise ValueError('Invalid body length')
            body=json.loads(self.rfile.read(n));
            if self.path=='/ask': result=run(body['query'],actor,body.get('telemetry_opt_in') is True)
            elif self.path=='/feedback': result=feedback(actor,body['trace_id'],body['value'])
            else: return self.reply(404,{'error':'Not found'})
            self.reply(200,result)
        except PermissionError: self.reply(403,{'error':'Permission denied'})
        except (ValueError,KeyError,TypeError): self.reply(400,{'error':'Invalid request'})
        except Exception: self.reply(500,{'error':'Request failed; check local configuration'})
if __name__=='__main__':
    print('Local demo: http://127.0.0.1:8000'); ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
