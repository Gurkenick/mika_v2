import math

def optimize_rotor_design(radius_m=0.12, rpm=1800, airflow_ms=3.5, thrust_n=2.0, rho=1.225):
    omega = (2.0 * math.pi * rpm) / 60.0
    v_tip = omega * radius_m
    tsr = round(v_tip / max(0.1, airflow_ms), 2)

    # Optimale Blattanzahl aus Schnelllaufzahl (TSR)
    if tsr >= 5.5:
        opt_blades = 2 if tsr > 7.5 else 3
        profile = "Freiflug / Drohne (wenig Wirbel-Interferenz)"
    elif tsr >= 2.5:
        opt_blades = 5
        profile = "Gehäuse-Lüfter (ausgewogen)"
    else:
        opt_blades = 7
        profile = "Radiator / Hochdruck (hohe Flächendeckung)"

    # Blatt-Verwindung (Twist) von 20% Radius (Wurzel) bis 100% (Spitze)
    twist_root = round(math.degrees(math.atan(airflow_ms / max(0.1, omega * (radius_m * 0.25)))) + 4.0, 1)
    twist_tip  = round(math.degrees(math.atan(airflow_ms / max(0.1, v_tip))) + 4.0, 1)

    # Vergleich: 1 großer Rotor (Fläche A) vs. 4 kleine Rotoren mit gleicher Gesamtfläche
    area_big = math.pi * (radius_m ** 2)
    p_big_w = (thrust_n ** 1.5) / math.sqrt(2.0 * rho * area_big)
    # 4 kleine Rotoren haben doppelte Gesamtlänge der Blattspitzen-Randwirbel (~18% Zusatzverlust)
    p_small4_w = p_big_w * 1.18
    lam_rotor = round(p_big_w / p_small4_w, 3)

    print(f"=== MIKA ROTORBLATT-OPTIMIERUNG (R={radius_m*100:.0f} cm | {rpm} RPM) ===")
    print(f"Schnelllaufzahl λ_TSR : {tsr} -> Optimum: {opt_blades} Blätter [{profile}]")
    print(f"Blatt-Verwindung      : Wurzel {twist_root}° -> Spitze {twist_tip}° (gleichmäßiger Auftrieb)")
    print(f"1 großer Rotor        : {p_big_w:.2f} W Ideal-Leistung")
    print(f"4 kleine Rotoren      : {p_small4_w:.2f} W (+18% Randwirbel-Verlust | Effizienz-Faktor λ={lam_rotor})")

if __name__ == "__main__":
    optimize_rotor_design()
