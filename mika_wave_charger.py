import subprocess
import time

def adb(cmd):
    return subprocess.check_output(["adb"] + cmd, stderr=subprocess.DEVNULL, encoding="utf-8").strip()

def get_batt():
    raw = adb(["shell", "dumpsys", "battery"])
    vals = dict((k.strip(), v.strip()) for line in raw.splitlines() if ":" in line for k, v in [line.split(":", 1)])
    return int(vals.get("level", 0).strip()), int(vals.get("voltage", 0).strip()), int(vals.get("temperature", 0).strip()) / 10.0

def run_wave_charge(target_pct=85, waves=3, on_sec=20, off_sec=8):
    print(f"\n=== MIKA WELLENLADUNG (PULSE-CHARGING) -> ZIEL {target_pct}% ===")
    try:
        for w in range(1, waves + 1):
            lvl, mv, temp = get_batt()
            if lvl >= target_pct or temp > 38.0:
                print(f"Ziel/Schutz erreicht ({lvl}% | {temp}°C) -> Wellenladung beendet.")
                break

            # Ladewelle aktiv
            adb(["shell", "dumpsys", "battery", "reset"])
            print(f"[WELLE {w}/{waves} -> LADEN ({on_sec}s)] Stand: {lvl}% | {mv} mV | {temp}°C")
            time.sleep(on_sec)

            # Ruhewelle (Ionen-Entspannung)
            adb(["shell", "dumpsys", "battery", "unplug"])
            lvl2, mv2, temp2 = get_batt()
            print(f"[WELLE {w}/{waves} -> PAUSE ({off_sec}s)] Ruhespannung: {mv2} mV | {temp2}°C")
            time.sleep(off_sec)
    finally:
        # Immer sauber auf normalen Ladezustand zurücksetzen
        adb(["shell", "dumpsys", "battery", "reset"])
        lvl, mv, temp = get_batt()
        print(f"\nWellen-Zyklus abgeschlossen -> Aktuell: {lvl}% | {mv} mV | {temp}°C")

if __name__ == "__main__":
    run_wave_charge(target_pct=85, waves=3, on_sec=15, off_sec=5)
