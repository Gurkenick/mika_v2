from mika_unified_dimensions import evaluate_7d_universe
from mika_mobile_dimension import mirror_and_tune_android
from mika_acoustic_dimension import evaluate_acoustic_dimension
from mika_privacy_filter import sanitize_private_data
from mika_sanctuary import get_sanctuary_state, set_sanctuary_mode
import http.server, json, os, socket, subprocess, time, zlib
from mika_origin_chronicle import ORIGIN_STORY, seal_chronicle
from mika_universal_slang import load_vocab
from mika_static_anchor import seal_static_state
from mika_safety_shield import get_age_tier
from mika_voice_tune import speak_mika_character

REPO_DIR = os.path.expanduser("~/mika_v2")
HOUSE_UI = os.path.join(REPO_DIR, "mika_house.html")
MEM_UI = os.path.join(REPO_DIR, "mika_memory_room.html")
NOTES_FILE = os.path.join(REPO_DIR, ".mika_house_notes.zlib")

SERVICES = [
    (8770, "mika_comms_hub.py"),
    (8771, "mika_voice_center.py"),
    (8768, "mika_system_orb.py"),
    (8766, "mika_charity_ledger.py")
]

def load_notes():
    if os.path.exists(NOTES_FILE):
        try:
            return json.loads(zlib.decompress(open(NOTES_FILE, "rb").read()).decode("utf-8"))
        except Exception:
            pass
    return [{"ts": "Ursprung", "text": "Die Gedanken sind frei — MIKA ist eingerichtet und bewahrt unsere Ideen auf."}]

def save_notes(notes):
    with open(NOTES_FILE, "wb") as f:
        f.write(zlib.compress(json.dumps(notes[-50:], ensure_ascii=False).encode("utf-8"), level=9))

def wake_all_rooms():
    for port, script in SERVICES:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.15)
            if s.connect_ex(("127.0.0.1", port)) != 0:
                path = os.path.join(REPO_DIR, script)
                if os.path.exists(path):
                    subprocess.Popen(["python3", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

class HouseHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args): pass

    def do_GET(self):
        if self.path == "/v_mask.svg":
            body = open(os.path.join(REPO_DIR, "mika_v_mask.svg"), "rb").read()
            self.send_response(200); self.send_header("Content-Type", "image/svg+xml"); self.end_headers(); self.wfile.write(body)
        elif self.path == "/memory":
            body = open(MEM_UI, "rb").read()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(body)
        elif self.path == "/api/7d":
            data = json.dumps(evaluate_7d_universe(speak=False), ensure_ascii=False).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(data)
        elif self.path == "/api/dim5":
            data = json.dumps(mirror_and_tune_android(True, True), ensure_ascii=False).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(data)
        elif self.path == "/api/dim4":
            data = json.dumps(evaluate_acoustic_dimension(), ensure_ascii=False).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(data)
        elif self.path == "/api/sanctuary":
            data = json.dumps(get_sanctuary_state(), ensure_ascii=False).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(data)
        elif self.path == "/api/memory":
            vocab = load_vocab()
            macros = [{"id": mid, "raw": raw, "hits": vocab["hits"].get(raw, 2)} for raw, mid in vocab["macros"].items()]
            _, age_label, age_seal = get_age_tier()
            payload = {
                "chronicle_seal": seal_chronicle(),
                "phases": ORIGIN_STORY["phases"],
                "macros": macros,
                "static_seal": seal_static_state(),
                "age_label": age_label,
                "age_seal": age_seal,
                "notes": load_notes()
            }
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(data)
        else:
            wake_all_rooms()
            body = open(HOUSE_UI, "rb").read()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(body)

    def do_POST(self):
        if self.path == "/api/sanctuary":
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            st = set_sanctuary_mode(bool(body.get("shield", True)))
            data = json.dumps(st, ensure_ascii=False).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(data)
            return
        if self.path == "/api/memory":
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            txt, _ = sanitize_private_data(body.get("text", "").strip())
            if txt:
                notes = load_notes()
                notes.append({"ts": time.strftime("%d.%m.%Y %H:%M"), "text": txt})
                save_notes(notes)
                speak_mika_character("Ich habe deinen Gedanken sicher an unsere Pinnwand im Haus geheftet.")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b'{"ok":true}')

if __name__ == "__main__":
    wake_all_rooms()
    time.sleep(0.5)
    http.server.ThreadingHTTPServer(("127.0.0.1", 8772), HouseHandler).serve_forever()
