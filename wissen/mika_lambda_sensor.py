import math

# Virtueller Lambda-Sensor: Berechnet Luft-Treibstoff-Verhaeltnis & EGT aus Flugphase + Luftdichte
def compute_lambda_telemetry(engine_type, fdr_phase, n1_pct, press_hpa=1013.25, temp_c=10.0):
    # 1. Reale Luftdichte vor Ort (kg/m3)
    rho = (press_hpa * 100.0) / (287.05 * (temp_c + 273.15))
    density_factor = rho / 1.225

    # 2. Basis-Lambda je Triebwerk & Lastzustand (N1%)
    if engine_type == "TURBOFAN":
        # Mantelstromtriebwerke laufen insgesamt mager (hoher Luftdurchsatz), bei Start fetter als im Cruise
        base_lambda = 3.6 - (n1_pct / 100.0) * 1.4
    elif engine_type == "KOLBENMOTOR":
        # Kolbenmotoren laufen beim Steigflug leicht fett (~0.88) zur Innenkuehlung, im Cruise mager (~1.05)
        base_lambda = 1.15 - (n1_pct / 100.0) * 0.30
    else:  # ROTOR / TURBOWELLE
        base_lambda = 2.8 - (n1_pct / 100.0) * 0.9

    real_lambda = round(base_lambda * density_factor, 2)
    # 3. Abgastemperatur (EGT in °C) & Wien'sche IR-Wellenlaenge ableiten
    egt_c = int(420 + (n1_pct * 4.8) / max(0.7, real_lambda * 0.55))
    ir_um = round(2897.8 / (egt_c + 273.15), 2)
    mixture = "FETT (Max-Schub/Kühlung)" if real_lambda < 0.98 else ("STÖCHIOMETRISCH" if real_lambda <= 1.05 else "MAGER (Luftüberschuss)")
    return real_lambda, mixture, egt_c, ir_um

if __name__ == "__main__":
    print("=== MIKA VIRTUELLER LAMBDA-SENSOR (VERBRENNUNG & IR-KOPPLUNG) ===\n")
    tests = [
        ("TURBOFAN",    "INITIAL_CLIMB",    89.0, 1018.0, 6.0),
        ("TURBOFAN",    "CRUISE_ECONOMY",   82.0, 1018.0, 6.0),
        ("KOLBENMOTOR", "TAKEOFF_ROTATION", 94.0, 1018.0, 6.0),
        ("ROTOR",       "APPROACH_DESCENT", 55.0, 1018.0, 6.0),
    ]
    for eng, ph, n1, p, t in tests:
        lam, mix, egt, ir = compute_lambda_telemetry(eng, ph, n1, p, t)
        print(f"{eng:12s} | {ph:16s} (N1:{n1:4.0f}%) -> Lambda: {lam:4.2f} [{mix:24s}] | EGT: {egt:3d}°C | IR: {ir:4.2f} µm")
