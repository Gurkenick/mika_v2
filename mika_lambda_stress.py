# MIKA Lambda-Prinzip: Kompakter Härtetest für Sensor-Konsistenz & Frühwarnung

def eval_lambda(name, measured, expected):
    lam = round(measured / max(0.01, expected), 2)
    if 0.85 <= lam <= 1.15:
        status = "GRÜN (Harmonie ~1.0)"
    elif lam < 0.60:
        status = "ROT (Sensor-Drift / Hänger isoliert!)"
    elif lam > 1.40:
        status = "ROT (Physik-Konflikt / Spoofing-Alarm!)"
    else:
        status = "GELB (Leichte Abweichung / Beobachtung)"
    print(f"{name:34s} | Messwert: {measured:6.1f} / Soll: {expected:6.1f} -> λ = {lam:4.2f} | {status}")

print("=== MIKA LAMBDA-PRINZIP: 4-SZENARIEN-HÄRTETEST ===\n")
eval_lambda("1. Normaler Airliner-Steigflug",     410.0, 400.0)
eval_lambda("2. 737-MAX / Baro-Höhen-Hänger",     250.0, 820.0)
eval_lambda("3. Kleinflugzeug mit Jet-Tempo",     610.0, 185.0)
eval_lambda("4. GPU-Ruhezustand (MIKA Eco)",       16.8,  18.5)
