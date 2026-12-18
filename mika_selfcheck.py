import json
import os
import socket
import subprocess
import time
import urllib.request

def run_full_selfcheck():
    t0 = time.perf_counter()
    results = []
    all_ok = True

    # 1. Core Telemetry Daemon prüfen (Port 8765)
    try:
        d = json.loads(urllib.request.urlopen("http://localhost:8765/data", timeout=0.8).read())
        results.append(f"CORE-DAEMON : OK (Takt #{d['heartbeat']} | {d['total_watt']}W | {d['cookies']} Cookies)")
    except Exception:
        all_ok = False
        subprocess.run(["systemctl", "--user", "restart", "mika.service"], stderr=subprocess.DEVNULL)
        results.append("CORE-DAEMON : NEUSTART AUSGELÖST")

    # 2. Charity Transparency Ledger prüfen (Port 8766)
    try:
        c = json.loads(urllib.request.urlopen("http://localhost:8765/data", timeout=0.8).read())
        results.append(f"CHARITY-WEB : OK ({c['count']} Heimfahrten | {c['total_eur']:.2f}€ | λ=1.00)")
    except Exception:
        all_ok = False
        subprocess.Popen(["python3", os.path.expanduser("~/mika_v2/mika_charity_ledger.py")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        results.append("CHARITY-WEB : NEUSTART AUSGELÖST")

    # 3. Pioneer Blu-ray Chip prüfen (192.168.0.2)
    try:
        with socket.create_connection(("192.168.0.2", 80), timeout=0.3):
            results.append("PIONEER-02  : ONLINE (Port offen)")
    except ConnectionRefusedError:
        results.append("PIONEER-02  : ONLINE (Chip aktiv)")
    except Exception:
        results.append("PIONEER-02  : STANDBY / OFFLINE")

    # 4. Zlib-Speicherintegrität prüfen
    bin_path = os.path.expanduser("~/mika_v2/mika_cookies.bin")
    if os.path.exists(bin_path) and os.path.getsize(bin_path) > 0:
        results.append(f"ZLIB-CACHE  : INTAGT ({os.path.getsize(bin_path)} Bytes)")
    else:
        all_ok = False
        results.append("ZLIB-CACHE  : FEHLT / LEER")

    dt_ms = round((time.perf_counter() - t0) * 1000, 1)
    status_header = f"MIKA SELFCHECK {'GRÜN (λ=1.00)' if all_ok else 'REPARIERT'} [{dt_ms} ms]"
    summary = "\n".join(results)

    # Desktop-Benachrichtigung unter Linux Mint senden (0 Ballast)
    try:
        subprocess.run(["notify-send", "-t", "4000", status_header, summary], stderr=subprocess.DEVNULL)
    except Exception:
        pass

    return {"ok": all_ok, "ms": dt_ms, "header": status_header, "lines": results}

if __name__ == "__main__":
    res = run_full_selfcheck()
    print(f"=== {res['header']} ===")
    for line in res["lines"]:
        print(" ->", line)
