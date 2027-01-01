"""Serve only the local Hẻm Hay Cười player and referenced resources on Windows loopback."""
import argparse
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit

from library_sources import WEB, check, read

MIME = {'.mp4':'video/mp4', '.webp':'image/webp', '.jpg':'image/jpeg', '.vtt':'text/vtt; charset=utf-8',
        '.woff2':'font/woff2', '.m3u8':'application/vnd.apple.mpegurl', '.js':'text/javascript; charset=utf-8',
        '.html':'text/html; charset=utf-8', '.css':'text/css; charset=utf-8', '.json':'application/json; charset=utf-8'}


def byte_range(header, size):
    """Resolve a single HTTP byte range to inclusive offsets, including suffix requests."""
    match = re.fullmatch(r'bytes=(\d*)-(\d*)',header.strip(),re.I)
    if not match or not any(match.groups()) or size <= 0:
        raise ValueError('Invalid byte range')
    a,b = match.groups()
    start = int(a) if a else max(0,size-int(b))
    end = min(int(b),size-1) if a and b else size-1
    if start > end:
        raise ValueError('Unsatisfiable byte range')
    return start,end


class LibraryServer(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 64

    def __init__(self, port=0, quiet=False):
        self.quiet = quiet
        self.files = {'index.html','player.js','style.css','episodes.json','assets/mit.webp','assets/mo.webp',
                      'assets/poster.webp','fonts/round.woff2','media/HEM-HAY-CUOI.m3u8','HEM-HAY-CUOI.m3u8'}
        for ep in read(WEB/'episodes.json'):
            for key in ('video','poster','vtt'):
                name = ep.get('localVideo',ep[key]) if key=='video' else ep[key]
                check(not name.startswith(('/', '\\')) and (WEB/name).resolve().is_relative_to(WEB.resolve()), 'Nonlocal resource')
                self.files.add(name)
        super().__init__(('127.0.0.1',port),Handler)

    @property
    def url(self):
        return f'http://127.0.0.1:{self.server_port}/'


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    server_version = 'HHC-local'
    disable_nagle_algorithm = True
    timeout = 20

    def do_GET(self):
        self.send_resource(True)

    def do_HEAD(self):
        self.send_resource(False)

    def log_message(self, fmt, *args):
        if not self.server.quiet:
            super().log_message(fmt,*args)

    def send_resource(self,body):
        try:
            name = unquote(urlsplit(self.path).path).lstrip('/') or 'index.html'
            if name not in self.server.files:
                self.send_error(404)
                return
            path = (WEB/name).resolve()
            if not path.is_relative_to(WEB.resolve()) or not path.is_file():
                self.send_error(404)
                return
            with path.open('rb') as stream:
                size = path.stat().st_size
                span = self.headers.get('Range')
                if span:
                    try:
                        start,end = byte_range(span,size)
                    except ValueError:
                        self.send_response(416)
                        self.send_header('Content-Range',f'bytes */{size}')
                        self.send_header('Content-Length','0')
                        self.end_headers()
                        return
                else:
                    start,end = 0,size-1
                remaining = end-start+1
                self.send_response(206 if span else 200)
                if span:
                    self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
                self.send_header('Accept-Ranges','bytes')
                self.send_header('Content-Type',MIME[path.suffix.lower()])
                self.send_header('Content-Length',str(remaining))
                self.send_header('X-Content-Type-Options','nosniff')
                self.send_header('Referrer-Policy','no-referrer')
                self.send_header('Cache-Control','private, max-age=3600' if path.suffix in ('.jpg','.webp','.woff2') else 'no-cache')
                self.end_headers()
                if body:
                    stream.seek(start)
                    while remaining:
                        chunk = stream.read(min(256*1024,remaining))
                        if not chunk:
                            raise OSError('Unexpected end of media')
                        self.wfile.write(chunk)
                        remaining -= len(chunk)
        except (ConnectionError,TimeoutError):
            # Browsers cancel an open media range when the user seeks or changes episodes.
            self.close_connection = True


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=8080)
    args = parser.parse_args()
    with LibraryServer(args.port) as server:
        print('Hẻm Hay Cười',server.url,flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
