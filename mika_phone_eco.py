import subprocess
import sys

def adb(cmd):
    return subprocess.check_output(["adb"] + cmd, stderr=subprocess.DEVNULL, encoding="utf-8").strip()

def optimize_and_check_phone():
    try:
        devs = adb(["devices"]).splitlines()[1:]
        if not any("device" in d for d in devs):
            print("Kein autorisiertes Handy gefunden. Bitte USB-Debugging aktivieren & am PC bestätigen.")
            return
    except Exception:
        print("ADB nicht installiert. Installiere mit: sudo apt-get install -y adb")
        return

    # 1. Echte Zell-Telemetrie auslesen
    batt_raw = adb(["shell", "dumpsys", "battery"])
    vals = dict((k.strip(), v.strip()) for line in batt_raw.splitlines() if ":" in line for k, v in [line.split(":", 1)])
    level = int(vals.get("level", 0).strip())
    volt_mv = int(vals.get("voltage", 0).strip())
    temp_c = int(vals.get("temperature", 0).strip()) / 10.0

    # Lambda-Zellstabilität (3400 mV = 0%, 4200 mV = 100%)
    expected_mv = 3400 + (level * 8.0)
    lam_cell = round(volt_mv / max(1.0, expected_mv), 3)

    print("=== MIKA SMART-PHONE ZELL- & ENERGIE-OPTIMIERUNG ===")
    print(f"Ladezustand   : {level}% | Echte Zellspannung: {volt_mv} mV | Temp: {temp_c}°C")
    print(f"Zell-Lambda   : λ_cell = {lam_cell} ({'STABIL' if lam_cell >= 0.96 else 'SPANNUNGSABFALL / VORSICHT'})")

    # 2. GPU-Animationen auf 0.5x (halbiert Lastspitzen beim Öffnen von Apps)
    for scale in ("window_animation_scale", "transition_animation_scale", "animator_duration_scale"):
        adb(["shell", "settings", "put", "global", scale, "0.5"])

    # 3. Adaptiven Akku & aggressives Doze-Tiefschlaf-Profil aktivieren
    adb(["shell", "settings", "put", "global", "adaptive_battery_management_enabled", "1"])
    adb(["shell", "dumpsys", "deviceidle", "enable"])

    print("-> GPU-Lastspitzen halbiert (Animationen 0.5x) & Android Doze-Tiefschlaf aktiviert!")

    # 4. Top-Hintergrund-Apps mit hohem Strombedarf anzeigen
    procs = adb(["shell", "ps", "-A", "-o", "NAME,RSS"]).splitlines()
    user_apps = sorted(
        [(p.split()[0], int(p.split()[1]) // 1024) for p in procs if "." in p and not p.startswith(("com.android.", "android.")) and len(p.split()) == 2],
        key=lambda x: x[1], reverse=True
    )[:6]

    print("\nTop Hintergrund-Apps im RAM (Kandidaten zum Schlafenlegen):")
    for pkg, mb in user_apps:
        print(f"  - {pkg:38s} ({mb} MB RAM)")

if __name__ == "__main__":
    optimize_and_check_phone()
