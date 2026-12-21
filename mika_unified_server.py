import http.server, json, os, threading
from mika_sign_language import translate_to_sign_language
from mika_research_daemon import load_journal, run_single_research_step

REPO = os.path.expanduser("~/mika_v2")
PAGES = {8777: "mika_2d_3d_node_matrix.html", 8778: "mika_sign_room.html", 8779: "mika_harmonic_circle.html"}
class Srv(http.server.ThreadingHTTPServer): allow_reuse_address = True

def mk(p):
    fp = os.path.join(REPO, PAGES[p])
    class H(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def do_GET(self):
        if self.path == "/gov":
            import os
            d = open("/dev/shm/mika_gov_status.json","rb").read() if os.path.exists("/dev/shm/mika_gov_status.json") else b"{\"mode\":\"Harmonisch\",\"pct\":55,\"watt\":\"32 W\",\"prime\":13,\"ram_mb\":89.7}"
            self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(d); return
            d = json.dumps(load_journal()).encode() if (p == 8779 and self.path == "/api/research") else open(fp, "rb").read()
            ct = "application/json" if (p == 8779 and self.path == "/api/research") else "text/html; charset=utf-8"
            self.send_response(200); self.send_header("Content-Type", ct); self.end_headers(); self.wfile.write(d)
        def do_POST(self):
            raw = self.rfile.read(int(self.headers.get("Content-Length", 0))).decode()
            res = {"signs": translate_to_sign_language(json.loads(raw or "{}").get("text", "HALLO"), False)} if p == 8778 else run_single_research_step(False)
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(json.dumps(res).encode())
    return H

os.nice(10)
[threading.Thread(target=Srv(("127.0.0.1", p), mk(p)).serve_forever, daemon=True).start() for p in PAGES]
threading.Event().wait()
