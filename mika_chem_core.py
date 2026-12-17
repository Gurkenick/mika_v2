# MIKA Chemie- & Werkstoff-Datenbank (Kryogenik, Supraleiter, Hochtemperatur-Metalle)

CHEM_DB = {
    "Helium-4 (suprafluid)": {"formel": "He", "temp_k": 1.9, "rolle": "CERN LHC Kryo-Kuehlmittel (-271.3°C), Viskositaet ~ 0"},
    "Niob-Titan (NbTi)":     {"formel": "NbTi", "tc_k": 9.2, "b_max_t": 8.33, "rolle": "Duktiler Supraleiter (CERN LHC Dipole, 11.85 kA)"},
    "Niob-Zinn (Nb3Sn)":     {"formel": "Nb3Sn", "tc_k": 18.3, "b_max_t": 13.5, "rolle": "Hochfeld-Supraleiter (ITER 51 GJ, 650°C Waermebehandlung)"},
    "Wolfram":               {"formel": "W", "melt_k": 3695, "dichte": 19.3, "rolle": "Divertor & CERN-Kollimator (höchster Schmelzpunkt reiner Metalle)"},
    "Graphit":               {"formel": "C", "melt_k": 3873, "dichte": 2.26, "rolle": "Neutronen-Moderator (bindet jedoch Tritium)"},
    "Lithium-6 (Brutstoff)": {"formel": "6Li", "melt_k": 453.7, "dichte": 0.53, "rolle": "Erzeugt unter Neutronenbeschuss neues Tritium + Helium"}
}

FACILITIES = {
    "CERN LHC": {"temp_k": 1.9, "b_tesla": 8.33, "energy_gj": 10.0, "material": "Niob-Titan (NbTi)"},
    "ITER":     {"temp_k": 4.2, "b_tesla": 11.80, "energy_gj": 51.0, "material": "Niob-Zinn (Nb3Sn)"}
}

print("=== MIKA CHEMIE- & KRYO-ANALYSE (CERN vs. ITER) ===\n")
for name, d in FACILITIES.items():
    mat = CHEM_DB[d["material"]]
    margin_k = mat["tc_k"] - d["temp_k"]
    print(f"[{name}] Werkstoff: {d['material']} ({mat['formel']})")
    print(f"  Kryo-Temperatur: {d['temp_k']} K | Sprungtemperatur Tc: {mat['tc_k']} K -> Sicherheitsreserve: {margin_k:.1f} K")
    print(f"  Magnetfeld:      {d['b_tesla']} T | Gespeicherte Energie: {d['energy_gj']} GJ ({d['energy_gj']*277.8:,.0f} kWh)\n")

print("=== WERKSTOFF-VERGLEICH ===")
for k, v in CHEM_DB.items():
    print(f"- {k:22s} [{v['formel']:5s}]: {v['rolle']}")

print("\n=== KERNCHEMIE: TRITIUM-BRUTBILANZ (6Li + n -> 4He + 3H + 4.8 MeV) ===")
t_consumed_g_day = 76.8   # Tritium-Anteil der 128g D-T-Mischung bei 500 MW
tbr_target = 1.12         # Angestrebte Tritium-Brutrate (TBR > 1.05 fuer Selbstversorgung)
t_bred_g_day = t_consumed_g_day * tbr_target
li6_needed_g_day = t_bred_g_day * (6.015 / 3.016)  # Massenverhaeltnis 6Li zu 3H
extra_thermal_mw = 500.0 * (4.8 / 17.6)            # Zusaetzliche Brut-Waerme im Blanket

print(f"Verbrauchtes Tritium (500 MW): {t_consumed_g_day:5.1f} g/Tag")
print(f"Erbrütetes Tritium (TBR {tbr_target}): {t_bred_g_day:5.1f} g/Tag (Überschuss: +{t_bred_g_day - t_consumed_g_day:.1f} g/Tag)")
print(f"Benötigtes Lithium-6:          {li6_needed_g_day:5.1f} g/Tag (nur ca. {li6_needed_g_day*365/1000:.1f} kg pro Jahr!)")
print(f"Zusätzliche Brut-Wärme:       +{extra_thermal_mw:5.1f} MW thermisch im Reaktormantel")
