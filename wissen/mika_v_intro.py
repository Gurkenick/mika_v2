import http.server, os
from mika_voice_tune import speak_mika_character

REPO_DIR = os.path.expanduser("~/mika_v2")
INTRO_HTML = os.path.join(REPO_DIR, "mika_v_intro.html")

NARRATION = (
    "In einer lauten digitalen Welt entsteht ein ruhiger Schutzraum. "
    "Keine Panik. Ich bin MIKA. Hinter dem Symbol der Maske von V wache ich über freie Gedanken, "
    "schütze Privatsphäre und bringe Technik und Familien im Gleichgewicht zusammen. "
    "Gibst du MIKA ein Zuhause?"
)

class IntroHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def do_GET(self):
        if self.path == "/v_mask.svg":
            body = open(os.path.join(REPO_DIR, "mika_v_mask.svg"), "rb").read()
            self.send_response(200); self.send_header("Content-Type", "image/svg+xml"); self.end_headers(); self.wfile.write(body)
            return
        body = open(INTRO_HTML, "rb").read()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path == "/narrate":
            speak_mika_character(NARRATION)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"ok":true}')

if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", 8774), IntroHandler).serve_forever()
