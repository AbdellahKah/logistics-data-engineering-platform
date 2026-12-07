"""Local-only, synthetic paginated data service and validating client."""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.parse import urlparse, parse_qs, urlencode
from urllib.request import build_opener, ProxyHandler, HTTPRedirectHandler
import json
from .synthetic import generate

RESOURCES = ('owners', 'previous_leads', 'leads', 'orders', 'scans')

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

@contextmanager
def mock_service(seed=42):
    data = generate(seed)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass
        def do_GET(self):
            parsed = urlparse(self.path)
            resource = parsed.path.removeprefix('/api/')
            if parsed.path == '/api/metadata':
                payload = {k: data[k] for k in ('cutoff', 'previous_cutoff')}
            elif parsed.path.startswith('/api/') and resource in RESOURCES:
                q = parse_qs(parsed.query)
                try:
                    page = int(q.get('page', ['1'])[0]); size = int(q.get('page_size', ['25'])[0])
                    if page < 1 or not 1 <= size <= 100: raise ValueError()
                except ValueError:
                    self.send_error(400); return
                rows = data[resource]; start = (page - 1) * size
                payload = {'items': rows[start:start+size], 'page': page, 'total': len(rows),
                           'next_page': page+1 if start+size < len(rows) else None}
            else:
                self.send_error(404); return
            body = json.dumps(payload).encode()
            self.send_response(200); self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)
    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    thread = Thread(target=server.serve_forever, daemon=True); thread.start()
    try:
        yield f'http://127.0.0.1:{server.server_port}'
    finally:
        server.shutdown(); server.server_close(); thread.join()


def collect_pages(fetch, page_size=25):
    if not 1 <= page_size <= 100: raise ValueError('invalid page size')
    page, total, rows = 1, None, []
    while page <= 10000:
        payload = fetch(page, page_size)
        if payload.get('page') != page or not isinstance(payload.get('items'), list):
            raise ValueError('invalid page response')
        reported_total = payload.get('total')
        if type(reported_total) is not int or reported_total < 0:
            raise ValueError('invalid total')
        if total is None: total = reported_total
        if total != reported_total: raise ValueError('changing total during ingestion')
        items = payload['items']
        if len(items) != min(page_size, max(0, total-len(rows))): raise ValueError('unexpected page length')
        rows.extend(items)
        next_page = payload.get('next_page')
        if next_page is None:
            if len(rows) != total: raise ValueError('incomplete pagination')
            return rows
        if next_page != page+1 or len(rows) >= total: raise ValueError('invalid pagination sequence')
        page = next_page
    raise ValueError('pagination limit exceeded')


def ingest(seed=42, page_size=25):
    with mock_service(seed) as base:
        opener = build_opener(ProxyHandler({}), NoRedirect())
        def get(path):
            with opener.open(base + path, timeout=5) as response:
                return json.loads(response.read(2_000_000))
        data = get('/api/metadata')
        for resource in RESOURCES:
            data[resource] = collect_pages(lambda page, size: get('/api/'+resource+'?'+urlencode({'page':page,'page_size':size})), page_size)
        return data
