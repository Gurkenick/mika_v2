import subprocess
import re

def check_phone_battery():
    try:
        out = subprocess.check_output(["adb", "shell", "dumpsys", "battery"], stderr=subprocess.DEVNULL, encoding="utf-8")
    except Exception:
        print("Kein ADB-Gerät verbunden (USB-Debugging am Handy aktivieren, sobald es bootet).")
        return

    vals = {}
    for line in out.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            vals[k.strip()] = v.strip()

    level = int(vals.get("level", 0))
    volt_mv = int(vals.get("voltage", 0))
    temp_c = int(vals.get("temperature", 0)) / 10.0
    health = vals.get("health", "?")

    # Lambda-Spannungsprüfung: Bei 80% sollte ein gesunder Li-Ion-Akku ~4050 - 4150 mV haben!
    expected_mv = 3400 + (level * 8.0)
    lam_volt = round(volt_mv / max(1.0, expected_mv), 3)

    print("=== MIKA SMART-BATTERY DIAGNOSE ===")
    print(f"Anzeige-Prozent : {level}% | Zellspannung: {volt_mv} mV | Temp: {temp_c}°C | Health-Code: {health}")
    print(f"Spannungs-Lambda: λ_batt = {lam_volt} (Soll ≈ 1.00)")
    if volt_mv < 3600 and level > 50:
        print("WARNUNG: Starke Zell-Alterung / Spannungseinbruch erkannt! Akku bricht unter Last zusammen.")

if __name__ == "__main__":
    check_phone_battery()
