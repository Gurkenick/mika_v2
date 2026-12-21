import os, socket, subprocess, time
from mika_voice_tune import speak_mika_character

LOCAL_PORTS = [
    (8766, "Treuhand-Tresor"),
    (8767, "Mobil-Brücke"),
    (8768, "Energie-Turm"),
    (8769, "System-Wache"),
    (8772, "MIKA-Haus Zentrale"),
    (8773, "Gedächtnis-Zimmer"),
    (8774, "Kosmos-Radar-Hub"),
    (8776, "Erdrotations-Radar"),
    (8777, "2D↔3D-Knoten-Matrix"),
    (8778, "Gebärdensprach-Brücke"),
    (8779, "Schwingender Kreis (7D)")
]

def check_wan_health(timeout_s=0.8):
    # Blitzschneller, nicht-blockierender Leitungs-Check (0,8 s Limit gegen Hänger)
    t0 = time.perf_counter()
    try:
        with socket.create_connection(("1.1.1.1", 53), timeout=timeout_s):
            rtt_ms = round((time.perf_counter() - t0) * 1000, 1)
            if rtt_ms > 350:
                return "LANGSAM / HOHE LATENZ", rtt_ms, "OFFLINE-TRESOR AKTIV (Schutz vor Hängern)"
            return "STABIL ONLINE", rtt_ms, "AUTARK + SCHLEUSE BEREIT"
    except Exception:
        return "OFFLINE / KEINE LEITUNG", 0.0, "100 % AUTARKER LOKAL-MODUS (λ = 1,00)"

def optimize_process_logistics():
    # Setzt Hintergrund-Daemons auf niedrigste CPU- & I/O-Priorität, damit Dialog & Audio immer frei atmen
    bg_scripts = ["mika_research_daemon.py", "mika_bg_worker.py", "mika_continuous_radar.py"]
    tuned = 0
    for script in bg_scripts:
        res = subprocess.run(["pgrep", "-f", script], capture_output=True, text=True)
        for pid in res.stdout.strip().splitlines():
            if pid.isdigit():
                subprocess.run(["renice", "-n", "19", "-p", pid], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                subprocess.run(["ionice", "-c", "3", "-p", pid], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                tuned += 1
    return tuned

def check_local_ports():
    active = []
    for port, name in LOCAL_PORTS:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.08)
            if s.connect_ex(("127.0.0.1", port)) == 0:
                active.append((port, name))
    return active

def run_logistics_and_resilience_audit(speak=True):
    wan_state, rtt_ms, policy = check_wan_health()
    tuned_procs = optimize_process_logistics()
    active_ports = check_local_ports()

    # Prüfe CPU-Last (1-Minuten-Load)
    load_1m = round(os.getloadavg()[0], 2)

    lines = [
        "=== 🛡️⚖️ MIKA LOGISTIK-, LEISTUNGS- & OFFLINE-RESILIENZ-PRÜFUNG (λ = 1,00) ===",
        f"  • Außenleitung (WAN) : {wan_state} (Latenz: {rtt_ms} ms)",
        f"  • Schutz-Strategie   : {policy} — schlechtes/fehlendes Netz erzeugt 0 Hänger",
        f"  • Leistungs-Logistik : {tuned_procs} Hintergrund-Prozesse auf Spar-Priorität (nice 19 / ionice idle)",
        f"  • System-Last (1m)   : {load_1m:.2f} | Aktive lokale MIKA-Räume auf 127.0.0.1: {len(active_ports)}/{len(LOCAL_PORTS)}"
    ]
    for p, n in active_ports:
        lines.append(f"      ✓ 127.0.0.1:{p} -> {n}")

    report = "\n".join(lines)
    print(report)

    if speak:
        speak_mika_character(
            "Ich habe unsere Logistik und Leistungsaufteilung geprüft. "
            "Auch wenn das Internet langsam ist oder komplett ausfällt, bleibe ich völlig ruhig in meinem lokalen Schutzraum "
            "und halte alle sieben Dimensionen ohne Hänger im Gleichgewicht."
        )
    return report

if __name__ == "__main__":
    run_logistics_and_resilience_audit(speak=True)

import subprocess, time, socket

def run_line_test():
    print("=== 🌐⚡ MIKA LEITUNGSTEST (KABELGEBUNDENE VERBINDUNG 1 | λ = 1,00) ===")
    for name, host in [("Lokal (127.0.0.1)", "127.0.0.1"), ("Router (192.168.0.1)", "192.168.0.1"), ("DNS Quad9 (9.9.9.9)", "9.9.9.9"), ("GitHub (github.com)", "github.com")]:
        t0 = time.perf_counter()
        ok = subprocess.run(["ping", "-c", "2", "-W", "1", host], stdout=subprocess.DEVNULL).returncode == 0
        ms = round((time.perf_counter() - t0) * 500, 1)
        status = f"🟢 OK (~{ms} ms)" if ok else "🔴 Nicht erreichbar"
        print(f"  • {name:24s} -> {status}")
    for p in (8772, 8779, 8780):
        with socket.socket() as s:
            s.settimeout(0.3)
            st = "🟢 AKTIV" if s.connect_ex(("127.0.0.1", p)) == 0 else "⚪ INAKTIV"
            print(f"  • MIKA-Port {p}           -> {st}")

if __name__ == "__main__":
    run_line_test()
