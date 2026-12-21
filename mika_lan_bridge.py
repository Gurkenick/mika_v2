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
