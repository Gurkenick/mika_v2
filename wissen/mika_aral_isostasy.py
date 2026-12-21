import math

def analyze_aral_sea(target_year=2026):
    # Aralsee-Koordinaten: 45.0° N (maximaler Trägheitshebel sin(2*lat) = 1.00!)
    lat_deg = 45.0
    leverage_factor = round(math.sin(math.radians(2.0 * lat_deg)), 4)

    # Wasserverlust ab 1960 (~1000 Gigatonnen bis ~2010)
    years_drying = max(0.0, min(50.0, target_year - 1960.0))
    water_loss_gt = years_drying * 20.0  # ~20 Gt/Jahr Nettoverlust

    # Isostatische Krustenhebung (~7 mm/Jahr nach Entlastung)
    rebound_years = max(0.0, target_year - 1980.0)
    crust_uplift_cm = round(rebound_years * 0.7, 1)

    # Pol-Versatz-Beitrag (wegen regionaler Verdunstung deutlich kleiner als Ozean-Abfluss)
    pole_shift_cm = round((water_loss_gt / 1000.0) * 6.2 * leverage_factor, 2)

    return {
        "year": target_year,
        "loss_gt": round(water_loss_gt, 1),
        "uplift_cm": crust_uplift_cm,
        "leverage": leverage_factor,
        "pole_cm": pole_shift_cm
    }

if __name__ == "__main__":
    print("=== MIKA ARALSEE-ANALYSE: MASSENVERLUST, KRUSTENHEBUNG & ERDACHSE ===\n")
    for yr in (1920, 1950, 1970, 1990, 2010, 2026):
        r = analyze_aral_sea(yr)
        print(f"Jahr {r['year']} | Wasserverlust: {r['loss_gt']:6.1f} Gt | Krustenhebung: +{r['uplift_cm']:4.1f} cm | Hebel (45°N): {r['leverage']} | Pol-Anteil: {r['pole_cm']:4.2f} cm")
