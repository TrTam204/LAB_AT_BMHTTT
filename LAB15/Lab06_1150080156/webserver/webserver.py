import os
from http.server import BaseHTTPRequestHandler, HTTPServer

HOST = "127.0.0.1"
PORT = int(os.environ.get("LAB6_PORT", "8080"))


class RoutingHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            status = 200
            text = "Hello, this is a simple web server!"
        elif self.path == "/admin":
            status = 200
            text = "Welcome to the admin page!"
        else:
            status = 404
            text = "Page not found"

        body = text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    server = HTTPServer((HOST, PORT), RoutingHandler)
    print(f"Server (B2) listening on http://{HOST}:{PORT}/ (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()
