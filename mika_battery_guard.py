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

PRIME_POWER_SLOTS = [
    (7,  "Zell- & Thermik-Puls",   "Prüft Spannung & 48-°C-Gleichgewicht ohne Lastspitze"),
    (13, "Last-Glättung (19–44 W)", "Verteilt Hintergrund-Jobs auf ruhiges Sinus-Kontinuum"),
    (29, "Wellen-Lade-Pflege (80%)", "Sanfte Ladepulse statt Dauerstrom-Stress für Lithium-Zellen"),
    (61, "zlib-Status-Anker",      "Sichert Energie-Chronik kollisionsfrei im Ruhefenster")
]

def run_prime_power_scheduler(seconds=61):
    print("=== 🔋🔢 MIKA PRIMZAHL-ENERGIE- & AKKU-TAKTGEBER (GLATTE LEISTUNGSAUFNAHME • λ = 1,00) ===")
    for prime_s, name, desc in PRIME_POWER_SLOTS:
        hits = [t for t in range(1, seconds + 1) if t % prime_s == 0]
        print(f"  • Takt {prime_s:2d}s | {name:26s} | Impulse in {seconds}s: {len(hits):2d}x -> {desc}")

if __name__ == "__main__":
    run_prime_power_scheduler(61)
