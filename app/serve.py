"""Serve Gas Line Fitter at http://localhost:8000 without browser caching.

Run from this folder:   python serve.py        (Windows)
                        python3 serve.py       (macOS / Linux)
Optional port:          python serve.py 8001

Same as `python -m http.server 8000`, except it tells the browser not to keep
old copies of the app, so a new version shows up straight after an update.
Stop it with Ctrl+C.
"""
import http.server
import os
import sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
os.chdir(os.path.dirname(os.path.abspath(__file__)))


class NoCache(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store, must-revalidate')
        self.send_header('Expires', '0')
        super().end_headers()


if __name__ == '__main__':
    print(f'Gas Line Fitter: open http://localhost:{PORT}   (Ctrl+C to stop)')
    http.server.ThreadingHTTPServer(('127.0.0.1', PORT), NoCache).serve_forever()
