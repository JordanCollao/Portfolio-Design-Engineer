#!/usr/bin/env python3
"""Local server on port 8765. Unlike `python3 -m http.server` it answers Range requests, so videos can be scrubbed."""
import http.server, os, re

class Handler(http.server.SimpleHTTPRequestHandler):
    def send_head(self):
        m = re.fullmatch(r'bytes=(\d+)-(\d*)', self.headers.get('Range', ''))
        path = self.translate_path(self.path)
        if not m or not os.path.isfile(path): return super().send_head()
        size = os.path.getsize(path); a = int(m[1]); b = min(int(m[2] or size - 1), size - 1)
        if a > b: self.send_error(416); return None
        f = open(path, 'rb'); f.seek(a)
        self.send_response(206)
        self.send_header('Content-Type', self.guess_type(path)); self.send_header('Content-Length', str(b - a + 1))
        self.send_header('Content-Range', f'bytes {a}-{b}/{size}'); self.end_headers()
        self.left = b - a + 1
        return f
    def copyfile(self, src, out):
        left = self.__dict__.pop('left', None)
        if left is None: return super().copyfile(src, out)
        try:
            while left > 0 and (chunk := src.read(min(65536, left))): out.write(chunk); left -= len(chunk)
        except (BrokenPipeError, ConnectionResetError): pass
    def end_headers(self):
        self.send_header('Accept-Ranges', 'bytes'); self.send_header('Cache-Control', 'no-cache'); super().end_headers()

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
http.server.ThreadingHTTPServer(('127.0.0.1', 8765), Handler).serve_forever()
