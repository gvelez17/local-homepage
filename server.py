#!/usr/bin/env python3
"""
Local homepage server.

Usage:
    python3 server.py [--port PORT] [--dir DIR]

Defaults to port 8033, serving from the directory containing this script.
"""
import argparse
import json
import os
from http.server import HTTPServer, SimpleHTTPRequestHandler

parser = argparse.ArgumentParser(description="Local homepage server")
parser.add_argument("--port", type=int, default=int(os.environ.get("HOMEPAGE_PORT", 8033)))
parser.add_argument("--dir", default=os.path.dirname(os.path.abspath(__file__)))
args = parser.parse_args()

PORT = args.port
SERVE_DIR = args.dir
JSON_PATH = os.path.join(SERVE_DIR, "homepage.json")


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=SERVE_DIR, **kwargs)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        if self.path and self.path.endswith(".json"):
            self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        if self.path == "/groups":
            with open(JSON_PATH) as f:
                data = json.load(f)
            groups = list(data.keys())
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(groups).encode())
        else:
            super().do_GET()

    def do_POST(self):
        if self.path == "/save":
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            try:
                data = json.loads(body)
                with open(JSON_PATH, "w") as f:
                    json.dump(data, f, indent=2)
                self._json_response({"ok": True})
            except Exception as e:
                self._json_response({"error": str(e)}, 400)

        elif self.path == "/add":
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            try:
                item = json.loads(body)
                group = item.pop("group", "Unsorted")
                with open(JSON_PATH) as f:
                    data = json.load(f)
                if group not in data:
                    data[group] = []
                data[group].append({"title": item["title"], "url": item["url"]})
                with open(JSON_PATH, "w") as f:
                    json.dump(data, f, indent=2)
                self._json_response({"ok": True})
            except Exception as e:
                self._json_response({"error": str(e)}, 400)
        else:
            self.send_response(404)
            self.end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def _json_response(self, obj, code=200):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(obj).encode())


if __name__ == "__main__":
    print(f"Homepage server on http://localhost:{PORT}")
    print(f"Open: http://localhost:{PORT}/homepage.html")
    HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
