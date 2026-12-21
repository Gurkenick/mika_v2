import http.server, socketserver, os
class H(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/gov":
            d = open("/dev/shm/mika_gov_status.json","rb").read() if os.path.exists("/dev/shm/mika_gov_status.json") else b"{\"mode\":\"Harmonisch\",\"pct\":55,\"watt\":\"32 W\",\"prime\":13,\"ram_mb\":89.7}"
            self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(d); return
        if self.path == "/": self.path = "/mika_harmonic_circle.html"
        return super().do_GET()
if __name__ == "__main__":
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", 8779), H) as httpd: httpd.serve_forever()
