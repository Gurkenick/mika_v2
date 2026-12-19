import http.server, os, socket, subprocess, time

REPO_DIR = os.path.expanduser("~/mika_v2")
HOUSE_UI = os.path.join(REPO_DIR, "mika_house.html")

SERVICES = [
    (8770, "mika_comms_hub.py"),
    (8771, "mika_voice_center.py"),
    (8768, "mika_system_orb.py"),
    (8766, "mika_charity_ledger.py")
]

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
        wake_all_rooms()
        body = open(HOUSE_UI, "rb").read()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    wake_all_rooms()
    time.sleep(0.5)
    http.server.ThreadingHTTPServer(("127.0.0.1", 8772), HouseHandler).serve_forever()
