import hashlib, http.server, json, os
from mika_self_identity import seal_self_identity
from mika_voice_tune import speak_mika_character

REPO_DIR = os.path.expanduser("~/mika_v2")
UI_FILE = os.path.join(REPO_DIR, "mika_seal_workshop.html")
SVG_FILE = os.path.join(REPO_DIR, "mika_v_mask.svg")

class WorkshopHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def do_GET(self):
        if self.path == "/v_mask.svg":
            body = open(SVG_FILE, "rb").read()
            self.send_response(200); self.send_header("Content-Type", "image/svg+xml"); self.end_headers(); self.wfile.write(body)
        else:
            body = open(UI_FILE, "rb").read()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(body)

    def do_POST(self):
        if self.path == "/save_seal":
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            svg = body.get("svg", "")
            if "<svg" in svg:
                with open(SVG_FILE, "w", encoding="utf-8") as f:
                    f.write(svg)
                short_id, _ = seal_self_identity()
                speak_mika_character("Unser verfeinerter Siegelring ist gespeichert und im Rats-Regelkreis geschlossen.")
                res = json.dumps({"ok": True, "seal": short_id}).encode("utf-8")
                self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(res)

if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", 8775), WorkshopHandler).serve_forever()
