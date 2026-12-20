import http.server, os

REPO_DIR = os.path.expanduser("~/mika_v2")
HTML_FILE = os.path.join(REPO_DIR, "mika_harmonic_circle.html")

class CircleHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def do_GET(self):
        body = open(HTML_FILE, "rb").read()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", 8779), CircleHandler).serve_forever()
