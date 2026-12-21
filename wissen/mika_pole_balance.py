import math

def analyze_pole_balance(target_year=2026):
    # Referenz-Basisjahr vor massiver Grundwasser-Entnahme & moderner Eisschmelze
    base_year = 1950.0
    dt_years = target_year - base_year

    # 1. Anthropogener Grundwasser-Beitrag (~4.36 cm/Jahr Richtung 64.16° E, Hauptphase ab ~1970)
    gw_years = max(0.0, target_year - 1970.0)
    gw_drift_cm = gw_years * 4.36

    # 2. Natürliche postglaziale Krusten-Ausgleichsdrift (~6.5 cm/Jahr Richtung 75° W)
    natural_drift_cm = dt_years * 6.50

    # 3. Geomagnetische Polwanderung (flüssiger Erdkern, ca. 45 km/Jahr Richtung Sibirien)
    mag_years = max(0.0, target_year - 1990.0)
    mag_drift_km = mag_years * 45.0

    # Lambda-Stabilitätsindex (Verhältnis Mensch-Anteil zu natürlicher Drift)
    lam_anthro = round(gw_drift_cm / max(1.0, natural_drift_cm), 3)

    return {
        "year": target_year,
        "gw_cm": round(gw_drift_cm, 1),
        "nat_cm": round(natural_drift_cm, 1),
        "mag_km": round(mag_drift_km, 1),
        "lam": lam_anthro
    }

if __name__ == "__main__":
    print("=== MIKA RÜCKRECHNUNG: ERDACHSE (GRUNDWASSER) VS. MAGNETPOL (ERDKERN) ===\n")
    for yr in (1920, 1950, 1970, 1990, 2010, 2026):
        r = analyze_pole_balance(yr)
        status = "VORINDUSTRIELLES GLEICHGEWICHT" if yr <= 1970 else f"MENSCH-DRIFT AKTIV (λ={r['lam']})"
        print(f"Jahr {r['year']} | Grundwasser-Achsversatz: {r['gw_cm']:6.1f} cm | Natur-Drift: {r['nat_cm']:6.1f} cm | Magnetpol-Drift: {r['mag_km']:6.1f} km | {status}")
