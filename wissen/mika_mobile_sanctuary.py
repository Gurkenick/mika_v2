import http.server
import json
import os
import subprocess
import time
from mika_sanctuary import get_sanctuary_state, set_sanctuary_mode
from mika_acoustic_dimension import evaluate_acoustic_dimension
from mika_privacy_filter import sanitize_private_data
from mika_house import load_notes, save_notes
from mika_voice_tune import speak_mika_character

REPO_DIR = os.path.expanduser("~/mika_v2")
MOBILE_UI = os.path.join(REPO_DIR, "mika_mobile_sanctuary.html")

def get_phone_telemetry():
    soc, mv, temp = 80, 3980, 26.0
    try:
        raw = subprocess.check_output(["adb", "shell", "dumpsys", "battery"], stderr=subprocess.DEVNULL, encoding="utf-8", timeout=1.0)
        vals = dict((k.strip(), v.strip()) for l in raw.splitlines() if ":" in l for k, v in [l.split(":", 1)])
        soc = int(vals.get("level", 80))
        mv = int(vals.get("voltage", 3980))
        temp = round(int(vals.get("temperature", 260)) / 10.0, 1)
    except Exception:
        pass
    return soc, mv, temp

class MobileSanctuaryHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path == "/v_mask.svg":
            body = open(os.path.join(REPO_DIR, "mika_v_mask.svg"), "rb").read()
            self.send_response(200); self.send_header("Content-Type", "image/svg+xml"); self.end_headers(); self.wfile.write(body)
            return
        if self.path == "/api/mobile_state":
            sanc = get_sanctuary_state()
            d4 = evaluate_acoustic_dimension()
            soc, mv, temp = get_phone_telemetry()
            payload = {
                "seal": sanc.get("seal", "ARTIKEL0"),
                "shield_closed": sanc.get("shield_closed", True),
                "d4_active": d4.get("mic_active", False),
                "soc": soc,
                "mv": mv,
                "temp": temp
            }
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(data)
        else:
            body = open(MOBILE_UI, "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length).decode("utf-8") if length else "{}"
        body = json.loads(raw)

        if self.path == "/api/mobile_lock":
            st = set_sanctuary_mode(shield_closed=True)
            data = json.dumps(st, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(data)
        elif self.path == "/api/mobile_note":
            clean_txt, hits = sanitize_private_data(body.get("text", "").strip())
            if clean_txt:
                notes = load_notes()
                notes.append({"ts": f"Handy • {time.strftime('%d.%m.%Y %H:%M')}", "text": clean_txt})
                save_notes(notes)
                speak_mika_character("Ich habe deinen Gedanken aus dem Handy-Schutzraum sicher an unsere Pinnwand geheftet.")
            data = json.dumps({"ok": True, "redacted": hits}).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(data)

if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", 8773), MobileSanctuaryHandler).serve_forever()
