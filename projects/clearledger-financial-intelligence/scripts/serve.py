"""Serve the sample to this computer only. Stop with Ctrl+C."""
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from pathlib import Path
import argparse
p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8772);a=p.parse_args()
root=Path(__file__).resolve().parents[1]/'dashboard/dist'
server=ThreadingHTTPServer(('127.0.0.1',a.port),partial(SimpleHTTPRequestHandler,directory=str(root)))
print(f'ClearLedger preview: http://127.0.0.1:{a.port}',flush=True)
server.serve_forever()
