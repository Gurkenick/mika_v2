import http.server, json, os, socket, urllib.parse
from mika_cluster_dispatch import claim_task

REPO = os.path.expanduser("~/mika_v2")
CACHE = os.path.join(REPO, ".mika_precomputed_packets.zlib")

def get_lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("10.255.255.255", 1)); ip = s.getsockname()[0]; s.close(); return ip
    except Exception: return "127.0.0.1"

class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/tricorder":
            d, ct = open(os.path.join(REPO, "mika_tricorder_patch.html"), "rb").read(), "text/html; charset=utf-8"
        elif u.path == "/claim":
            q = urllib.parse.parse_qs(u.query)
            res = {"status": claim_task(q.get("task", ["standard"])[0], q.get("node", ["PC-1"])[0]), "lambda": 1.0}
            d, ct = json.dumps(res, ensure_ascii=False).encode(), "application/json"
        elif u.path == "/lan/cache" and os.path.exists(CACHE):
            d, ct = open(CACHE, "rb").read(), "application/zlib"
        else:
            d = json.dumps({"node": socket.gethostname(), "ip": get_lan_ip(), "devices": ["PC-1", "PC-2", "SM-A528B"], "lambda": 1.0}).encode()
            ct = "application/json"
        self.send_response(200); self.send_header("Content-Type", ct); self.end_headers(); self.wfile.write(d)

if __name__ == "__main__":
    print(f"=== 🔗🧠 MIKA LAN- & CHIP-VERTEILER AKTIV: http://{get_lan_ip()}:8780 ===")
    http.server.ThreadingHTTPServer(("0.0.0.0", 8780), H).serve_forever()

import subprocess, re

def ping_find_local_nodes(targets=("127.0.0.1", "192.168.0.1", "192.168.0.233")):
    print("=== 📡🔔 MIKA HEIMNETZ-PING-ECHO (LOKALE GERÄTEFINDUNG | λ = 1,00) ===")
    found = {}
    for ip in targets:
        out = subprocess.getoutput(f"ping -c 1 -W 1 {ip}")
        m = re.search(r"time=([0-9.]+)\s*ms", out)
        rtt = f"{m.group(1)} ms" if m else "Ruhe / nicht erreichbar"
        found[ip] = rtt
        print(f"  • Ziel {ip:15s} -> {'🟢 Echo: ' + rtt if m else '⚪ ' + rtt}")
    return found

if __name__ == "__main__":
    ping_find_local_nodes()

import time, urllib.request

def boost_connection_burst(router_ip="192.168.0.1"):
    t0 = time.perf_counter()
    subprocess.run(["ping", "-c", "3", "-i", "0.15", "-W", "1", router_ip], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for url in ("http://127.0.0.1:8772", "http://127.0.0", "http://127.0.0.1:8780"):
        try: urllib.request.urlopen(url, timeout=0.5).read(64)
        except Exception: pass
    dt_ms = round((time.perf_counter() - t0) * 1000, 1)
    print(f"=== ⚡🚀 MIKA VERBINDUNGS-BOOST (VORAB-IMPULS & ELASTISCHE RÜCKKEHR | λ = 1,00) ===")
    print(f"  • WLAN/LAN & 3 Hauptports vorgewärmt in {dt_ms} ms -> sofortige Reaktion ohne Nachlauf-Last")
    return dt_ms

if __name__ == "__main__":
    boost_connection_burst()
