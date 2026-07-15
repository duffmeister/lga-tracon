#!/usr/bin/env python3
"""
LGA TRACON local server
  - Serves static files (index.html etc.) from this directory
  - Proxies /adsb/* → https://opendata.adsb.fi/api/*
    so the browser never makes a cross-origin request

Usage:
    python3 server.py
    open http://localhost:8080
"""
import http.server
import urllib.request
import urllib.error
import sys

PORT = 8080
ADSB_BASE = "https://opendata.adsb.fi/api"


class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/adsb/"):
            api_path = self.path[5:]          # strip /adsb  →  /v3/lat/...
            api_url  = ADSB_BASE + api_path
            try:
                req = urllib.request.Request(
                    api_url,
                    headers={"User-Agent": "LGA-TRACON/1.0"}
                )
                with urllib.request.urlopen(req, timeout=9) as resp:
                    body = resp.read()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(body)
            except urllib.error.HTTPError as e:
                self.send_response(e.code)
                self.end_headers()
            except Exception as e:
                self.send_response(502)
                self.end_headers()
                self.wfile.write(str(e).encode())
        else:
            super().do_GET()

    def log_message(self, fmt, *args):
        # Suppress /adsb proxy noise; keep file-serve logs
        if not self.path.startswith("/adsb/"):
            super().log_message(fmt, *args)


if __name__ == "__main__":
    server = http.server.HTTPServer(("", PORT), Handler)
    print(f"LGA TRACON  →  http://localhost:{PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
        sys.exit(0)
