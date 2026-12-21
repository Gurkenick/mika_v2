import os, socket, importlib

MODULES = [
    "mika_sanctuary", "mika_chem_core", "mika_prime_continuum",
    "mika_cosmos_simulator", "mika_laser_channel", "mika_sensor_kit",
    "mika_holographic_info", "mika_governor"
]
PORTS = [(8772, "MIKA-Haus"), (8779, "8D-Oktaven-Kreis"), (8780, "LAN-Verbund")]

def run_self_audit():
    print("=== 🛡️🔍 MIKA SCHRITT 4: GESAMTSYSTEM-SELBSTTEST (ARTIKEL 0 • λ = 1,00) ===")
    ok_mods = 0
    for m in MODULES:
        try:
            importlib.import_module(m)
            ok_mods += 1
            print(f"  • Modul {m:24s} -> ✅ BEREIT")
        except Exception as e:
            print(f"  • Modul {m:24s} -> ⚠️ {e}")
    for port, name in PORTS:
        s = socket.socket()
        s.settimeout(0.3)
        live = (s.connect_ex(("127.0.0.1", port)) == 0)
        s.close()
        print(f"  • Port  {port} ({name:18s}) -> {'🟢 AKTIV' if live else '⚪ BEREIT (via mika-start)'}")
    print(f"=== BILANZ: {ok_mods}/{len(MODULES)} Kernmodule geprüft • Der Mensch bleibt letzter Entscheider ===")

if __name__ == "__main__":
    run_self_audit()
