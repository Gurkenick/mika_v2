import http.server, json, os, threading
from mika_sign_language import translate_to_sign_language
from mika_research_daemon import load_journal, run_single_research_step

REPO_DIR = os.path.expanduser("~/mika_v2")

ROUTES = {
    8777: ("mika_2d_3d_node_matrix.html", "2D↔3D-Knoten-Matrix"),
    8778: ("mika_sign_room.html", "Gebärdensprach-Brücke"),
    8779: ("mika_harmonic_circle.html", "Schwingender Kreis (7D)")
}

def make_handler(port):
    html_file, title = ROUTES[port]
    full_path = os.path.join(REPO_DIR, html_file)

    class UnifiedHandler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args): pass

        def do_GET(self):
            if port == 8779 and self.path == "/api/research":
                data = json.dumps(load_journal(), ensure_ascii=False).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(data)
                return

            body = open(full_path, "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):
            length = int(self.headers.get("Content-Length", 0))
            raw = self.rfile.read(length).decode("utf-8") if length else "{}"
            if port == 8778 and self.path == "/api/sign":
                payload = json.loads(raw)
                res = translate_to_sign_language(payload.get("text", "HALLO FRIEDEN FAMILIE"), speak=False)
                out = json.dumps({"signs": res}, ensure_ascii=False).encode("utf-8")
            elif port == 8779 and self.path == "/api/step":
                out = json.dumps(run_single_research_step(speak_summary=False), ensure_ascii=False).encode("utf-8")
            else:
                out = b'{"ok":true}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(out)

    return UnifiedHandler

def start_unified_router():
    os.nice(10)
    for port in ROUTES:
        srv = class ReusableHTTP(http.server.ThreadingHTTPServer): allow_reuse_address = True
    for port in ROUTES:
        srv = ReusableHTTP(("127.0.0.1", port), make_handler(port))
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
    print("=== ⚡⭕ MIKA ZENTRAL-ROUTER AKTIV (3 RÄUME IN 1 PROZESS • PORTS 8777–8779) ===")
    threading.Event().wait()

if __name__ == "__main__":
    start_unified_router()
