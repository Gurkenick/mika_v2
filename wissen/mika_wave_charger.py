import subprocess
import time

def adb(cmd):
    return subprocess.check_output(["adb"] + cmd, stderr=subprocess.DEVNULL, encoding="utf-8").strip()

def get_batt():
    raw = adb(["shell", "dumpsys", "battery"])
    vals = dict((k.strip(), v.strip()) for l in raw.splitlines() if ":" in l for k, v in [l.split(":", 1)])
    return int(vals.get("level", 0)), int(vals.get("voltage", 0)), int(vals.get("temperature", 0)) / 10.0

def monitor_2pct_steps(target_pct=84, step_pct=2):
    lvl, mv, temp = get_batt()
    last_reported = lvl
    print(f"=== MIKA 2%-DELTA-LADEWÄCHTER AKTIV (Start: {lvl}% | {mv} mV | {temp}°C -> Ziel: {target_pct}%) ===")

    try:
        while True:
            lvl, mv, temp = get_batt()
            if temp > 39.0:
                print(f"[TEMP-SCHUTZ] {temp}°C erreicht -> Bitte Ladekabel kurz abziehen!")
                subprocess.run(["notify-send", "MIKA Akku-Schutz", f"Temperatur {temp}°C – Bitte abstecken!"], stderr=subprocess.DEVNULL)
                break

            if lvl >= target_pct:
                print(f"[ZIEL ERREICHT] {lvl}% ({mv} mV | {temp}°C) -> Optimaler Eco-Ladestand!")
                subprocess.run(["notify-send", "MIKA Eco-Charge Fertig", f"Akku bei {lvl}% ({mv} mV) – Kann abgesteckt werden!"], stderr=subprocess.DEVNULL)
                break

            if (lvl - last_reported) >= step_pct:
                print(f"[+2% SCHRITT] Stand: {lvl}% | Spannung: {mv} mV | Temp: {temp}°C")
                last_reported = lvl

            time.sleep(20)  # Ruhiger 20-Sekunden-Takt (kein CPU-Wecken)
    except KeyboardInterrupt:
        print("\nLadewächter beendet.")

if __name__ == "__main__":
    monitor_2pct_steps(target_pct=84, step_pct=2)
