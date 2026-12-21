import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

HOST = "127.0.0.1"
PORT = int(os.environ.get("LAB6_PORT", "8080"))
BASE = Path(__file__).resolve().parent
PAGES = {
    "/": "index.html",
    "/admin": "admin.html",
}


class HtmlHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        filename = PAGES.get(self.path)
        if filename is not None:
            file_path = BASE / filename
            body = file_path.read_text(encoding="utf-8").encode("utf-8")
            status = 200
            ctype = "text/html; charset=utf-8"
        else:
            body = "Page not found".encode("utf-8")
            status = 404
            ctype = "text/plain; charset=utf-8"

        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    server = HTTPServer((HOST, PORT), HtmlHandler)
    print(f"HTML Server listening on http://{HOST}:{PORT}/ (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()
