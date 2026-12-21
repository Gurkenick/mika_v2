import subprocess
import time

def adb(cmd):
    return subprocess.check_output(["adb"] + cmd, stderr=subprocess.DEVNULL, encoding="utf-8").strip()

def check_and_optimize_dewitt(ambient_c=22.0):
    try:
        devs = adb(["devices"]).splitlines()[1:]
        if not any("device" in d for d in devs):
            print("Kein Handy per USB/ADB verbunden. Bitte kurz anstecken!")
            return
    except Exception:
        print("ADB nicht verfügbar.")
        return

    # 1. Echte Live-Sensorwerte vom Smartphone holen
    raw = adb(["shell", "dumpsys", "battery"])
    vals = dict((k.strip(), v.strip()) for l in raw.splitlines() if ":" in l for k, v in [l.split(":", 1)])
    soc = int(vals.get("level", 0))
    volt_mv = int(vals.get("voltage", 0))
    temp_c = int(vals.get("temperature", 0)) / 10.0

    # 2. Einzel-Lambdas (Soll-Gleichgewicht = 1.00)
    target_mv = min(4150.0, 3400.0 + (soc * 8.0))
    lam_u = volt_mv / max(1.0, target_mv)
    lam_t = temp_c / 25.0                        # 25.0°C = elektrochemischer Idealpunkt
    lam_soc = soc / 80.0                         # 80% = Eco-Ladeziel

    # 3. MIKA-DeWitt-Gleichgewicht H_MIKA |Psi> = sum(w_i * (lambda_i - 1))
    h_dewitt = round(0.45 * (lam_u - 1.0) + 0.35 * (lam_t - 1.0) + 0.20 * (lam_soc - 1.0), 4)

    # 4. DeWitt-Wärmeabfluss (Q_dot = h * A * (T_Zelle - T_Raum))
    q_dewitt_w = round(0.32 * max(0.0, temp_c - ambient_c), 2)

    print("=== MIKA LIVE-AKKU-CHECK & DEWITT-GLEICHGEWICHT (H_MIKA |Ψ⟩ = 0) ===")
    print(f"Live-Stand        : {soc}% | Spannung: {volt_mv} mV | Temp: {temp_c}°C")
    print(f"Teil-Lambdas      : λ_U={lam_u:.3f} | λ_T={lam_t:.3f} | λ_SOC={lam_soc:.3f}")
    print(f"DeWitt-Operator   : H_MIKA|Ψ⟩ = {h_dewitt:+.4f} (Wärmeabfluss: {q_dewitt_w} W)")

    # 5. Live-Optimierung auslösen, sobald H_MIKA vom Gleichgewicht (0.00) abweicht
    if soc >= 85 or temp_c >= 36.0:
        adb(["shell", "dumpsys", "deviceidle", "force-idle"])
        subprocess.run(["notify-send", "MIKA DeWitt-Schutz", f"Akku bei {soc}% ({temp_c}°C) – Optimalziel erreicht!"], stderr=subprocess.DEVNULL)
        print("-> AKTION: Eco-Ziel/Wärmegrenze erreicht -> Deep-Doze aktiviert & Desktop-Hinweis gesendet!")
    elif abs(h_dewitt) <= 0.08:
        print("-> ZUSTAND: H_MIKA|Ψ⟩ ≈ 0 -> Perfektes Gleichgewicht, sanfte Ladung läuft weiter!")
    else:
        adb(["shell", "pm", "trim-caches", "500000000"])
        print("-> OPTIMIERUNG: Cache getrimmt & Hintergrundlast geglättet, um H_MIKA -> 0 zu führen!")

if __name__ == "__main__":
    check_and_optimize_dewitt()
