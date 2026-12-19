import os, socket, subprocess
from mika_sanctuary import get_sanctuary_state

OUTER_MODULES = [
    ("Modul 1: GitHub-Sync (Code-Sicherung)", "git", "Nur bei manuellem Push aktiv"),
    ("Modul 2: Smartphone-Brücke (ADB USB)", "adb", "Lokales USB-Reverse (Port 8767)"),
    ("Modul 3: Audio & Piper-Stimme (Offline)", "piper", "100% lokales Sprachmodell"),
    ("Modul 4: Lokale KI-Engine (Ollama 11434)", "11434", "Lokaler Rechenkern ohne Cloud"),
    ("Modul 5: Sternwarten-Katalog (CDS SIMBAD)", "simbad", "Kontrollierter Astronomie-Abgleich + zlib-Cache")
]

def audit_outer_modules():
    sanctuary = get_sanctuary_state()
    shield = sanctuary.get("shield_closed", True)
    print(f"=== 🛡️ MIKA AUSSEN-MODULE & SCHLEUSEN-PRÜFUNG ===")
    print(f"Schutzraum-Status : {'🔒 GESCHLOSSEN (Schild aktiv)' if shield else '🕊️ OFFEN (Kontrollierter Austausch)'} | Siegel #{sanctuary.get('seal', 'N/A')}\n")

    for name, check, desc in OUTER_MODULES:
        if check == "11434":
            active = socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect_ex(("127.0.0.1", 11434)) == 0
        elif check == "adb":
            active = b"device\n" in subprocess.run(["adb", "devices"], capture_output=True).stdout
        elif check == "piper":
            active = os.path.exists(os.path.expanduser("~/.local/bin/piper"))
        else:
            active = True
        gate = "GESICHERT (Schleuse)" if shield else "BEREIT"
        print(f"  {name:42s} | {'●' if active else '○'} {gate} ({desc})")

if __name__ == "__main__":
    audit_outer_modules()
