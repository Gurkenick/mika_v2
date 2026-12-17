import json, os, subprocess

def compute_global_lambda():
    # 1. Hardware-Lambda (Reale GPU-Watt vs. 18W Eco-Sollwert in Stufe 0)
    gpu_w = float(subprocess.getoutput("nvidia-smi --query-gpu=power.draw --format=csv,noheader,nounits").strip() or 18.0)
    lam_hw = gpu_w / 18.5

    # 2. Luftraum-Lambda (Letzter Scan vs. gelernte Basislinie)
    rmem = json.load(open("/home/nick/mika_v2/mika_radar_memory.json")) if os.path.exists("/home/nick/mika_v2/mika_radar_memory.json") else {}
    avg_fl = max(1.0, rmem.get("avg_flights", 35.0))
    last_hist = rmem.get("history", ["Ziele: 35"])[-1]
    cur_fl = float(last_hist.split("Ziele:")[1].split()[0]) if "Ziele:" in last_hist else avg_fl
    lam_sky = cur_fl / avg_fl

    # 3. Sensor-Plausibilitaets-Lambda (Triebwerks-Lambda / Sollwert 2.55)
    tmem = json.load(open("/home/nick/mika_v2/mika_tower_knowledge.json")) if os.path.exists("/home/nick/mika_v2/mika_tower_knowledge.json") else {}
    eng_lam = tmem.get("last_lambda", {}).get("lambda", 2.55)
    lam_eng = eng_lam / 2.55

    # Gewichteter Gesamt-System-Lambda-Wert (Idealwert = 1.00)
    lam_total = round((lam_hw * 0.4 + lam_sky * 0.3 + lam_eng * 0.3), 2)
    state = "HARMONIE (Optimal ~1.0)" if 0.85 <= lam_total <= 1.15 else "DRIFT / ANPASSUNG AKTIV"
    return lam_total, state, round(lam_hw, 2), round(lam_sky, 2), round(lam_eng, 2)

if __name__ == "__main__":
    tot, st, hw, sky, eng = compute_global_lambda()
    print(f"=== MIKA SYSTEM-LAMBDA-BILANZ ===")
    print(f"Gesamt-Lambda: {tot:.2f} [{st}] (HW: {hw:.2f} | Luftraum: {sky:.2f} | Triebwerk: {eng:.2f})")
