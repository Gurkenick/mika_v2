import subprocess

def adb(cmd):
    return subprocess.check_output(["adb"] + cmd, stderr=subprocess.DEVNULL, encoding="utf-8").strip()

# Sichere Liste unnötiger Hintergrund-Dienste (Telefon, WhatsApp & System bleiben 100% intakt!)
SAFE_TRIM_PACKAGES = [
    "com.samsung.android.da.daagent",          # Device Health / Telemetrie-Agent
    "com.sec.android.diagmonagent",            # Diagnose-Berichte
    "com.samsung.android.rubin.app",           # Customization / Profil-Tracking
    "com.samsung.android.app.spage",           # Samsung Free / News-Feed
    "com.samsung.android.bixby.agent",         # Bixby Voice Hintergrunddienst
    "com.samsung.android.visionintelligence",  # Bixby Vision
    "com.samsung.android.aremoji",             # AR-Emoji Hintergrunddienst
    "com.samsung.android.ardrawing",           # AR-Doodle
    "com.aura.oobe.samsung",                   # App-Vorschläge / Werbung
    "com.facebook.system",                     # Vorinstallierter Facebook-Stub
    "com.facebook.appmanager",                 # Vorinstallierter Facebook-Updater
    "com.facebook.services"                    # Vorinstallierte Facebook-Hintergrunddienste
]

def trim_phone_processes():
    installed = set(line.replace("package:", "").strip() for line in adb(["shell", "pm", "list", "packages", "-e"]).splitlines())
    trimmed = 0

    print("=== MIKA SMARTPHONE PROZESS- & TELEMETRIE-KÜRZUNG ===\n")
    for pkg in SAFE_TRIM_PACKAGES:
        if pkg in installed:
            try:
                adb(["shell", "pm", "disable-user", "--user", "0", pkg])
                print(f"  [GEKÜRZT] {pkg}")
                trimmed += 1
            except Exception:
                pass

    # Zusätzlich WLAN- & Bluetooth-Hintergrund-Scans abschalten, wenn WLAN/BT aus ist
    adb(["shell", "settings", "put", "global", "wifi_scan_always_enabled", "0"])
    adb(["shell", "settings", "put", "global", "ble_scan_always_enabled", "0"])
    print("  [FUNK]    Dauerhafte WLAN- & Bluetooth-Hintergrundscans deaktiviert")

    mem = [l for l in adb(["shell", "cat", "/proc/meminfo"]).splitlines() if "MemAvailable" in l][0]
    print(f"\nErgebnis: {trimmed} unnötige Dienste deaktiviert | {mem.strip()}")

if __name__ == "__main__":
    trim_phone_processes()
