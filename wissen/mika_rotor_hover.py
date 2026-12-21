import math
from mika_persistent import MikaPersistentEngine

mika = MikaPersistentEngine()

def eval_rotor_hover(name, rpm_pct, pitch_deg, in_ground_effect=True):
    # Vereinfachte Leistungsberechnung (Hover-Watt-Äquivalent)
    # Niedrige RPM + optimaler Pitch (~9-11°) + Bodeneffekt = minimaler Verbrauch
    ground_factor = 0.80 if in_ground_effect else 1.00
    profile_drag = (rpm_pct / 100.0) ** 3 * 120.0
    pitch_efficiency = 1.0 + abs(10.0 - pitch_deg) * 0.08
    power_watt = round(profile_drag * pitch_efficiency * ground_factor, 1)

    # Eco-Sollwert für stabilen Schwebezustand: 95.0 W
    res = mika.evaluate(name, power_watt, 95.0)
    lam = round(power_watt / 95.0, 2)
    print(f"{name:32s} | RPM:{rpm_pct:3d}% | Pitch:{pitch_deg:4.1f}° | Leistung:{power_watt:5.1f}W -> λ={lam:4.2f} | {res or 'RECYCLED (0 Müll)'}")

print("=== MIKA ROTOR-BLATT: SPARSAMER SCHWEBEZUSTAND ===\n")
eval_rotor_hover("1. Hohe Drehzahl (unruhig)",     110,  6.0, False)
eval_rotor_hover("2. Freier Schwebeflug (OGE)",     95, 10.0, False)
eval_rotor_hover("3. Eco-Hover im Bodeneffekt",     88, 10.5, True)
eval_rotor_hover("4. Eco-Hover (Wiederholung)",     88, 10.5, True)
mika.save_cookies()
