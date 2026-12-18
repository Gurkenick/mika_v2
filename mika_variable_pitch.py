import math

def compare_fixed_vs_variable_pitch(thrust_n=25.0, radius_m=0.35, rho=1.225, pitch_deg=9.5):
    area = math.pi * (radius_m ** 2)
    # 1. Ideale Schwebeleistung (Strahltheorie)
    p_ideal_w = (thrust_n ** 1.5) / math.sqrt(2.0 * rho * area)

    # 2. Starrer Rotor (Fixed Pitch): Motor muss Drehzahl ständig nachregeln (Motor-Wirkungsgrad ~76%, Profil-Güte 0.72)
    p_fixed_w = p_ideal_w / (0.76 * 0.72)

    # 3. Verstellbares Rotorblatt (Variable Pitch im Optimalwinkel 9.5°): Motor läuft im Bestpunkt (~91%, Profil-Güte 0.84)
    angle_penalty = 1.0 + 0.015 * ((pitch_deg - 9.5) ** 2)
    p_var_w = (p_ideal_w * angle_penalty) / (0.91 * 0.84)

    saving_pct = round((1.0 - (p_var_w / p_fixed_w)) * 100.0, 1)
    lam_hover = round(p_var_w / p_fixed_w, 3)

    print(f"=== MIKA SCHWEBEZUSTAND: STARR VS. VERSTELLBARES ROTORBLATT (Schub: {thrust_n} N) ===")
    print(f"Ideale Strahl-Leistung     : {p_ideal_w:6.1f} W (Medium-Dichte ρ = {rho} kg/m³)")
    print(f"Starrer Propeller (Fixed)  : {p_fixed_w:6.1f} W (Drehzahl-Pumpen & Teillast-Verlust)")
    print(f"Verstell-Blatt ({pitch_deg}° Pitch): {p_var_w:6.1f} W (Motor im Bestpunkt -> -{saving_pct}% Strom! | λ={lam_hover})")

if __name__ == "__main__":
    compare_fixed_vs_variable_pitch(thrust_n=25.0, radius_m=0.35, rho=1.225, pitch_deg=9.5)
