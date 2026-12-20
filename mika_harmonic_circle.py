import json
from mika_research_daemon import load_journal, run_single_research_step
import http.server, os

REPO_DIR = os.path.expanduser("~/mika_v2")
HTML_FILE = os.path.join(REPO_DIR, "mika_harmonic_circle.html")

class CircleHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def do_GET(self):
        if self.path == "/api/research":
            data = json.dumps(load_journal(), ensure_ascii=False).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(data)
            return
        body = open(HTML_FILE, "rb").read()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path == "/api/step":
            j = run_single_research_step(speak_summary=True)
            data = json.dumps(j, ensure_ascii=False).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(data)

if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", 8779), CircleHandler).serve_forever()
