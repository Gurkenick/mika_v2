def fuse_aircraft_altimeters(gps_alt_m, radar_alt_m, qnh_hpa, moon_tide_m):
    # 1. Reale Meeresspiegel-Höhe über dem WGS84-Ellipsoid (GPS - Radar)
    sea_surface_wgs84_m = gps_alt_m - radar_alt_m

    # 2. Inverser Barometer-Effekt (1 hPa unter 1013.25 hPa hebt das Meer um ~1 cm)
    baro_surge_m = (1013.25 - qnh_hpa) * 0.01

    # 3. Verbleibende Geoid-Schwerefeld-Höhe (Erdkrümmungs-Delle/-Beule)
    geoid_undulation_m = sea_surface_wgs84_m - moon_tide_m - baro_surge_m

    # 4. Lambda-Prüfung: Stimmt die Baro-Höhe mit der GPS-Höhe überein?
    baro_alt_m = gps_alt_m - (baro_surge_m * 8.3)  # ~8.3 m Höhenfehler pro hPa
    lam_alt = round(gps_alt_m / max(1.0, baro_alt_m), 4)

    return {
        "sea_wgs84_m": round(sea_surface_wgs84_m, 2),
        "baro_surge_m": round(baro_surge_m, 2),
        "geoid_m": round(geoid_undulation_m, 2),
        "lam_alt": lam_alt
    }

if __name__ == "__main__":
    # Beispiel: Landanflug über der Nordsee (Cuxhaven) bei Sturmtief (985 hPa) & Ebbe (-1.53 m)
    res = fuse_aircraft_altimeters(gps_alt_m=341.20, radar_alt_m=300.00, qnh_hpa=985.0, moon_tide_m=-1.53)
    print("=== MIKA FLUGZEUG-HÖHENMESSER-FUSION (GPS + RADAR + BARO + MOND) ===")
    print(f"Meeresspiegel über WGS84 : {res['sea_wgs84_m']:+.2f} m")
    print(f"Sturm-/Luftdruck-Hub     : {res['baro_surge_m']:+.2f} m (QNH 985 hPa)")
    print(f"Erd-Schwerefeld (Geoid)  : {res['geoid_m']:+.2f} m")
    print(f"Altimeter-Konsistenz λ   : {res['lam_alt']} (Druck-Höhenkorrektur aktiv)")
