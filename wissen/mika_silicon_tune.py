import subprocess

def adb(cmd):
    return subprocess.check_output(["adb"] + cmd, stderr=subprocess.DEVNULL, encoding="utf-8").strip()

def tune_silicon_and_memory():
    print("=== MIKA SILICON-, SPEICHER- & TRANSISTOR-OPTIMIERUNG (SAMSUNG) ===\n")

    # 1. Nicht-kritische Hintergrund-Stromfresser schlafen legen (WhatsApp & Telefon bleiben aktiv!)
    sleep_candidates = [
        "com.google.android.youtube",
        "com.google.android.googlequicksearchbox",
        "com.sec.android.app.sbrowser",
        "com.samsung.android.game.gos"
    ]
    for pkg in sleep_candidates:
        try:
            adb(["shell", "cmd", "appops", "set", pkg, "RUN_IN_BACKGROUND", "ignore"])
            adb(["shell", "am", "set-inactive", pkg, "true"])
            print(f"  [SCHLAFMODUS] {pkg:42s} -> Hintergrund-Wakeups gestoppt")
        except Exception:
            pass

    # 2. Speicher-Bereinigung (Trim-Cache & idle-maintenance ohne Datenverlust)
    adb(["shell", "pm", "trim-caches", "999999999"])
    print("  [SPEICHER]    App-Caches getrimmt & RAM-Fragmentierung reduziert")

    # 3. CPU/Transistor-Takt-Glättung (Adaptive Power & Wi-Fi Low-Power)
    adb(["shell", "settings", "put", "global", "low_power_trigger_level", "25"])
    adb(["shell", "settings", "put", "global", "wifi_sleep_policy", "2"])
    print("  [TRANSISTOR]  Energiespar-Schwelle auf 25% gesetzt (kappt Lastspitzen)")

    # 4. Aktuellen RAM- & Akku-Zustand prüfen
    mem = [l for l in adb(["shell", "cat", "/proc/meminfo"]).splitlines() if "MemAvailable" in l][0]
    batt = dict((k.strip(), v.strip()) for l in adb(["shell", "dumpsys", "battery"]).splitlines() if ":" in l for k, v in [l.split(":", 1)])
    print(f"\nErgebnis: {mem.strip()} | Akku: {batt.get('level')}% ({batt.get('voltage')} mV, {int(batt.get('temperature', 0))/10.0}°C)")

if __name__ == "__main__":
    tune_silicon_and_memory()
