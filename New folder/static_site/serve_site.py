"""
Small static server to serve the project root so the static site can fetch
the `attendance/` CSV files. Run this from the project root (or just execute
the script) and then open http://127.0.0.1:8000/static_site/index.html

Usage:
    python static_site/serve_site.py

"""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
PORT = 8000

def main():
    os.chdir(str(ROOT))
    addr = ('', PORT)
    print(f"Serving project root {ROOT} on http://127.0.0.1:{PORT}/")
    print("Open http://127.0.0.1:8000/static_site/index.html in your browser")
    server = ThreadingHTTPServer(addr, SimpleHTTPRequestHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nShutting down')
        server.server_close()

if __name__ == '__main__':
    main()
