import contextlib, http.server, io, json, os, subprocess
from mika_3channel_voting import mika_council_vote
from mika_voice_bridge import route_voice_or_text

REPO_DIR = os.path.expanduser("~/mika_v2")
UI_FILE = os.path.join(REPO_DIR, "mika_fast_ui.html")

class HubHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def do_GET(self):
        html = open(UI_FILE, "rb").read()
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(html)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))).decode("utf-8"))
        if self.path == "/ask":
            q = body.get("q", "").strip()
            low = q.lower()
            buf = io.StringIO()
            code_obj = None
            if any(k in low for k in ("hilf", "statisch", "status", "eco", "spiel", "wörterbuch", "alter", "wie geht", "alles klar", "hallo", "heho", "servus")):
                pref = q if low.startswith(("mika", "hey mika", "hallo mika", "heho mika")) else f"MIKA, {q}"
                with contextlib.redirect_stdout(buf):
                    route_voice_or_text(pref)
                spoken = "Befehl im Regelkreis geprüft und ausgeführt."
            else:
                with contextlib.redirect_stdout(buf):
                    ok, fn, code, lesson = mika_council_vote(q)
                if ok:
                    code_obj = {"filename": fn, "code": code}
                    print("Lesehilfe:\n" + lesson)
                    spoken = f"Der MIKA-Rat hat zugestimmt. Datei {fn} liegt zur Bestätigung bereit."
                else:
                    spoken = "Der MIKA-Rat hat die Anfrage aus Sicherheitsgründen abgelehnt."
            res = json.dumps({"reply": buf.getvalue().strip(), "spoken": spoken, "code_obj": code_obj}, ensure_ascii=False).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(res)

        elif self.path == "/exec":
            fn = os.path.basename(body.get("filename", "mika_out.py"))
            code = body.get("code", "")
            target = os.path.join(REPO_DIR, fn)
            with open(target, "w", encoding="utf-8") as f:
                f.write(code + "\n")
            cmd = ["python3", target] if fn.endswith(".py") else ["bash", target]
            r = subprocess.run(cmd, cwd=REPO_DIR, capture_output=True, text=True, timeout=20)
            out = (r.stdout + r.stderr).strip() or f"Gespeichert unter {fn} (Exit {r.returncode})"
            res = json.dumps({"ok": r.returncode == 0, "output": out}, ensure_ascii=False).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(res)

if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", 8770), HubHandler).serve_forever()
