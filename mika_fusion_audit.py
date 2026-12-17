import math, subprocess

# Werkstoff-Konstanten (Chemie & Physik)
MATERIALS = {
    "Wolfram (W)": {"melt_c": 3422, "density": 19.3, "lambda": 173.0, "tritium_trap": "Minimal"},
    "Graphit (C)": {"melt_c": 3600, "density": 2.26, "lambda": 130.0, "tritium_trap": "Hoch (Schwaemmeffekt)"}
}

# Reaktor-Projekte (Heizung MW, Fusion MW, B-Feld Tesla, Divertor-Last MW/m2)
PROJECTS = [
    {"name": "ITER (Tokamak)",          "p_heat": 50.0, "p_fus": 500.0, "b_tesla": 11.8, "q_div": 15.0},
    {"name": "SPARC (Kompakt-Tokamak)", "p_heat": 25.0, "p_fus": 140.0, "b_tesla": 12.2, "q_div": 20.0},
    {"name": "Wendelstein 7-X (Stellarator)", "p_heat": 10.0, "p_fus": 0.0, "b_tesla": 3.0, "q_div": 10.0}
]

MU_0 = 4 * math.pi * 1e-7
E_FUSION_J = 17.6 * 1.60218e-13  # 17.6 MeV pro D-T-Reaktion in Joule
M_PAIR_KG = (2.014 + 3.016) * 1.66054e-27  # Masse D + T Atompaar

print("=== MIKA PHYSIK- & MATERIAL-PRÜFUNG: FUSIONSREAKTOREN ===\n")
for p in PROJECTS:
    q_factor = p["p_fus"] / p["p_heat"] if p["p_fus"] > 0 else 0.0
    p_mag_bar = ((p["b_tesla"] ** 2) / (2 * MU_0)) / 1e5
    # Brennstoffverbrauch pro Tag (86400s) in Gramm
    reactions_per_s = (p["p_fus"] * 1e6) / E_FUSION_J
    fuel_g_day = reactions_per_s * M_PAIR_KG * 1000 * 86400
    # Temperatur-Differenz ueber 6mm Wolfram-Kachel (bei 150°C Kuehlwasser)
    t_surf_w = 150.0 + (p["q_div"] * 1e6 * 0.006) / MATERIALS["Wolfram (W)"]["lambda"]
    status = "SICHER (<3422°C)" if t_surf_w < 3422 else "KRITISCH"

    print(f"[{p['name']}]")
    print(f"  Q-Faktor:       {q_factor:5.1f}  (Fusion: {p['p_fus']:.0f} MW / Heizung: {p['p_heat']:.0f} MW)")
    print(f"  Magnetdruck:    {p_mag_bar:5.1f} bar bei {p['b_tesla']} Tesla")
    print(f"  Brennstoff/Tag: {fuel_g_day:5.1f} g (Deuterium + Tritium)")
    print(f"  Wolfram-Wand:   {t_surf_w:5.0f} °C Oberflaeche bei {p['q_div']} MW/m² -> {status}\n")

# Vergleich mit deinem lokalen MIKA-System
gpu_w = subprocess.getoutput("nvidia-smi --query-gpu=power.draw --format=csv,noheader,nounits").strip()
print(f"[MIKA LOKAL-VERGLEICH] Deine GTX 980 Ti zieht aktuell {gpu_w} W -> ITER leistet das {500e6 / float(gpu_w):,.0f}-fache.")
