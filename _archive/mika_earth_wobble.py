import datetime
import math

def calc_earth_axis_wobble(utc_dt=None):
    if utc_dt is None:
        utc_dt = datetime.datetime.now(datetime.timezone.utc)

    j2000 = datetime.datetime(2000, 1, 1, 12, 0, tzinfo=datetime.timezone.utc)
    days = (utc_dt - j2000).total_seconds() / 86400.0
    T = days / 36525.0  # Julianische Jahrhunderte seit J2000.0

    # 1. Präzession der Erdachse (25.772-Jahres-Kreisel, ca. 50.29"/Jahr)
    precession_arcsec = 5028.796195 * T + 1.1054348 * (T ** 2)
    precession_deg = precession_arcsec / 3600.0

    # 2. Mondknoten-Periode (18.6 Jahre) & Nutation (Nicken der Erdachse)
    omega_moon = math.radians((125.04452 - 1934.136261 * T) % 360.0)
    nutation_lon_arcsec = -17.20 * math.sin(omega_moon)
    nutation_obl_arcsec = +9.20 * math.cos(omega_moon)

    # 3. Wahre Schiefe der Ekliptik (inkl. säkularer Drift & Nutation)
    mean_obliquity = 23.4392911 - (46.8150 * T) / 3600.0
    true_obliquity = mean_obliquity + (nutation_obl_arcsec / 3600.0)

    # 4. Polbewegung (Chandler-Wobble 433 Tage + Jahres-Komponente in Metern)
    chandler_phase = 2.0 * math.pi * (days / 433.0)
    annual_phase   = 2.0 * math.pi * (days / 365.25)
    xp_m = 4.2 * math.cos(chandler_phase) + 2.8 * math.cos(annual_phase)
    yp_m = 4.2 * math.sin(chandler_phase) + 2.5 * math.sin(annual_phase)
    wobble_radius_m = math.hypot(xp_m, yp_m)

    # Lambda-Stabilitätswert der Erdachse
    lam_axis = round(true_obliquity / 23.4392911, 7)

    return {
        "utc": utc_dt.strftime("%Y-%m-%d %H:%M UTC"),
        "precession_arcsec": round(precession_arcsec, 2),
        "precession_deg": round(precession_deg, 4),
        "nutation_obl_arcsec": round(nutation_obl_arcsec, 2),
        "true_obliquity_deg": round(true_obliquity, 6),
        "pole_x_m": round(xp_m, 2),
        "pole_y_m": round(yp_m, 2),
        "wobble_radius_m": round(wobble_radius_m, 2),
        "lam_axis": lam_axis
    }

if __name__ == "__main__":
    w = calc_earth_axis_wobble()
    print(f"=== MIKA ERDACHSE: PRÄZESSION, NUTATION & CHANDLER-WOBBLE ({w['utc']}) ===")
    print(f"Präzession seit J2000   : {w['precession_arcsec']}\" ({w['precession_deg']}° Kreiseldrift)")
    print(f"Nutation (Mond-Nicken)  : {w['nutation_obl_arcsec']:+}\"")
    print(f"Wahre Achsneigung       : {w['true_obliquity_deg']}° (λ_axis = {w['lam_axis']})")
    print(f"Pol-Taumeln (Chandler)  : X={w['pole_x_m']:+.2f} m, Y={w['pole_y_m']:+.2f} m (Abstand: {w['wobble_radius_m']:.2f} m)")
