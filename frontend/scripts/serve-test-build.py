"""Serve the compiled dashboard with its Pages headers during browser tests."""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HEADERS = [
    tuple(line.strip().split(": ", 1))
    for line in Path("dist/_headers").read_text().splitlines()
    if line.startswith("  ")
]


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory="dist", **kwargs)

    def end_headers(self):
        for name, value in HEADERS:
            self.send_header(name, value)
        super().end_headers()


ThreadingHTTPServer(("127.0.0.1", 14837), Handler).serve_forever()
