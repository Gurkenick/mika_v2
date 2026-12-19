from mika_mic_link import shape_artistic_expression, check_mic_hardware, get_hardware_mic_state, ARTISTIC_STYLES
import http.server
import json
import os
import shutil
import socket
import subprocess
from mika_comms_hub import mika_sovereign_response

REPO_DIR = os.path.expanduser("~/mika_v2")
UI_FILE = os.path.join(REPO_DIR, "mika_voice_ui.html")
PIPER_BIN = os.path.expanduser("~/.local/bin/piper")
MODEL_PATH = os.path.expanduser("~/mika_v2/voice_model/de_DE-eva_k-x_low.onnx")

PROFILES = {
    "warm":  {"length": "1.16", "bass": "3.5", "lowpass": "6500", "label": "Sanft & Warm (MIKA Standard)"},
    "night": {"length": "1.24", "bass": "4.5", "lowpass": "5200", "label": "Flüster-Ruhe (Abendmodus)"},
    "clear": {"length": "1.06", "bass": "2.0", "lowpass": "7800", "label": "Klar & Präsent"}
}
CURRENT_PROFILE = {"name": "warm", "art": "scifi"}

def speak_with_profile(text, prof_name=None):
    p = PROFILES.get(prof_name or CURRENT_PROFILE["name"], PROFILES["warm"])
    clean = text.replace("\n", " ").replace('"', "").replace("'", "").strip()[:360]
    if not clean:
        return
    if os.path.exists(PIPER_BIN) and os.path.exists(MODEL_PATH):
        if shutil.which("ffmpeg"):
            cmd = (
                f'echo "{clean}" | "{PIPER_BIN}" --model "{MODEL_PATH}" '
                f'--length_scale {p["length"]} --noise_scale 0.52 --noise_w 0.68 --sentence_silence 0.38 --output-raw | '
                f'ffmpeg -loglevel quiet -f s16le -ar 16000 -ac 1 -i - '
                f'-af "equalizer=f=180:width_type=o:width=2:g={p["bass"]},lowpass=f={p["lowpass"]},aecho=0.8:0.88:22:0.12" '
                f'-f s16le -ar 16000 -ac 1 - | aplay -r 16000 -f S16_LE -t raw - >/dev/null 2>&1 &'
            )
        else:
            cmd = (
                f'echo "{clean}" | "{PIPER_BIN}" --model "{MODEL_PATH}" '
                f'--length_scale {p["length"]} --sentence_silence 0.38 --output-raw | '
                f'aplay -r 16000 -f S16_LE -t raw - >/dev/null 2>&1 &'
            )
        subprocess.Popen(["bash", "-c", cmd])
    else:
        subprocess.Popen(["spd-say", "-l", "de", "-r", "-15", clean], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def get_channel_matrix():
    return {
        "Piper Neural-Stimme": os.path.exists(PIPER_BIN) and os.path.exists(MODEL_PATH),
        "Kommunikationsraum (8770)": socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect_ex(("127.0.0.1", 8770)) == 0,
        "2x-ESC Schnellruf (X11)": subprocess.run(["pgrep", "-f", "mika_esc_double.py"], capture_output=True).returncode == 0,
        "Handy-Brücke (ADB)": b"device\n" in subprocess.run(["adb", "devices"], capture_output=True).stdout,
        "Mikrofon-Hardware": check_mic_hardware()[0],
        "hw_mic_on": get_hardware_mic_state()[0],
        "hw_mic_label": get_hardware_mic_state()[1],
        "profile": CURRENT_PROFILE["name"],
        "profile_label": PROFILES[CURRENT_PROFILE["name"]]["label"]
    }

class VoiceCenterHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path == "/v_mask.svg":
            body = open(os.path.join(REPO_DIR, "mika_v_mask.svg"), "rb").read()
            self.send_response(200); self.send_header("Content-Type", "image/svg+xml"); self.end_headers(); self.wfile.write(body)
            return
        if self.path == "/status":
            data = json.dumps(get_channel_matrix()).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(data)
        else:
            body = open(UI_FILE, "rb").read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length).decode("utf-8"))
        if self.path == "/profile":
            name = body.get("name", "warm")
            if name in PROFILES:
                CURRENT_PROFILE["name"] = name
                speak_with_profile(f"Stimmprofil auf {PROFILES[name]['label']} umgestellt.", name)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"ok":true}')
        elif self.path == "/art":
            art = body.get("art", "scifi")
            if art in ARTISTIC_STYLES:
                CURRENT_PROFILE["art"] = art
                speak_with_profile(f"Ausdrucksweise auf {ARTISTIC_STYLES[art]['name']} eingestellt.")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b'{"ok":true}')
            return
        elif self.path == "/say":
            q = body.get("q", "").strip()
            reply, spoken, _ = mika_sovereign_response(q)
            artistic_spoken = shape_artistic_expression(spoken, CURRENT_PROFILE["art"])
            speak_with_profile(artistic_spoken)
            data = json.dumps({"reply": reply}, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(data)

if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", 8771), VoiceCenterHandler).serve_forever()
