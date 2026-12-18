import datetime
import math
import os
from PIL import Image, ImageDraw

OMEGA_EARTH = 7.2921159e-5   # Erdrotation in rad/s (1 Siderischer Tag = 23h 56m 4s)
R_EQUATOR   = 6378137.0      # Äquatorradius in m
G_CONST     = 6.67430e-11
M_MOON      = 7.342e22       # Mondmasse in kg
D_MOON      = 384400000.0    # Mittlere Monddistanz in m

def get_moon_subpoint(utc_dt):
    """Berechnet den aktuellen Sublunar-Punkt (wo der Mond genau im Zenit steht)."""
    j2000 = datetime.datetime(2000, 1, 1, 12, 0, tzinfo=datetime.timezone.utc)
    days = (utc_dt - j2000).total_seconds() / 86400.0
    # Mittlere ekliptikale Länge & Neigung des Mondes
    L = math.radians((218.316 + 13.176396 * days) % 360.0)
    M = math.radians((134.963 + 13.064993 * days) % 360.0)
    lon_ecl = L + math.radians(6.289) * math.sin(M)
    eps = math.radians(23.439)
    ra = math.atan2(math.sin(lon_ecl) * math.cos(eps), math.cos(lon_ecl))
    dec = math.asin(math.sin(eps) * math.sin(lon_ecl))
    # Greenwich Mean Sidereal Time (GMST)
    gmst = math.radians((280.46061837 + 360.98564736629 * days) % 360.0)
    sub_lon = math.degrees((ra - gmst + math.pi) % (2 * math.pi) - math.pi)
    sub_lat = math.degrees(dec)
    return sub_lat, sub_lon

def calc_ocean_and_rotation(name, lat, lon, moon_lat, moon_lon, max_tidal_range_m=2.0):
    phi = math.radians(lat)
    # 1. Lokale Erdrotationsgeschwindigkeit (v = Omega * R * cos(phi))
    v_rot_kmh = (OMEGA_EARTH * R_EQUATOR * math.cos(phi)) * 3.6
    # 2. Coriolis-Parameter f = 2 * Omega * sin(phi) (in 10^-4 s^-1)
    coriolis = 2.0 * OMEGA_EARTH * math.sin(phi) * 1e4

    # 3. Gezeiten-Potential aus Mond-Zenitwinkel psi (cos(psi))
    p1, p2 = math.radians(lat), math.radians(moon_lat)
    dl = math.radians(lon - moon_lon)
    cos_psi = math.sin(p1) * math.sin(p2) + math.cos(p1) * math.cos(p2) * math.cos(dl)
    # P2-Legendre-Polynom: (3*cos^2(psi) - 1) / 2 -> zwei Flutberge (Zenit & Nadir)!
    tide_factor = 0.5 * (3.0 * (cos_psi ** 2) - 1.0)
    sea_tide_m = round(tide_factor * max_tidal_range_m, 2)
    crust_tide_cm = round(tide_factor * 28.0, 1)  # Feste Erdkruste hebt/senkt sich um ±28 cm!
    lam_tide = round(1.0 + (sea_tide_m / 10.0), 3)

    return v_rot_kmh, coriolis, sea_tide_m, crust_tide_cm, lam_tide

def run_ocean_simulation():
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    m_lat, m_lon = get_moon_subpoint(now_utc)

    print(f"=== MIKA MEERES-, ERDROTATIONS- & MOND-GEZEITEN-ANALYSE ({now_utc.strftime('%Y-%m-%d %H:%M UTC')}) ===")
    print(f"Aktueller Mond-Zenitpunkt über der Erde: {m_lat:+.2f}° Breite, {m_lon:+.2f}° Länge\n")

    locations = [
        ("Neuötting (Land/Kruste)",  48.24,  12.68, 0.0),
        ("Nordsee (Cuxhaven)",       53.87,   8.70, 3.2),
        ("Nordatlantik (Brest)",     48.39,  -4.49, 6.1),
        ("US-Ostküste (New York)",   40.71, -74.01, 1.6),
        ("Pazifik (Tokio Bucht)",    35.65, 139.77, 1.8),
        ("Äquator (Galapagos)",      -0.95, -90.97, 1.9),
    ]

    for name, lat, lon, trange in locations:
        v_rot, cor, sea_m, crust_cm, lam = calc_ocean_and_rotation(name, lat, lon, m_lat, m_lon, trange)
        print(f"{name:24s} | Rot.: {v_rot:6.1f} km/h | Coriolis: {cor:+.3f} | Meer: {sea_m:+5.2f} m | Kruste: {crust_cm:+5.1f} cm | λ={lam}")

    # Karten-Overlay mit globalem Gezeiten-Feld & Mond-Zenit zeichnen
    W, H = 1600, 800
    bg_path = os.path.expanduser("~/mika_v2/earth_bluemarble.jpg")
    img = Image.open(bg_path).convert("RGB").resize((W, H)) if os.path.exists(bg_path) else Image.new("RGB", (W, H), (10, 18, 28))
    draw = ImageDraw.Draw(img, "RGBA")

    # Gezeiten-Wellenfeld (Zenit-Flutberg + Gegen-Flutberg auf der ErdRückseite)
    for gx in range(0, W, 20):
        for gy in range(0, H, 20):
            lon = (gx / W) * 360.0 - 180.0
            lat = 90.0 - (gy / H) * 180.0
            _, _, _, crust_cm, _ = calc_ocean_and_rotation("", lat, lon, m_lat, m_lon, 1.0)
            if crust_cm > 10.0:
                draw.rectangle([gx, gy, gx + 19, gy + 19], fill=(88, 166, 255, int(min(95, crust_cm * 2.5))))
            elif crust_cm < -8.0:
                draw.rectangle([gx, gy, gx + 19, gy + 19], fill=(248, 81, 73, int(min(70, abs(crust_cm) * 3.0))))

    # Mond-Zenitpunkt & Nadir-Gegenpunkt einzeichnen
    mx = int((m_lon + 180.0) / 360.0 * W)
    my = int((90.0 - m_lat) / 180.0 * H)
    draw.ellipse([mx - 12, my - 12, mx + 12, my + 12], fill=(255, 230, 100, 240), outline=(255, 255, 255, 255))
    draw.text((mx + 15, my - 8), f"MOND-ZENIT ({m_lat:+.1f}°, {m_lon:+.1f}°)", fill=(255, 230, 100, 255))

    for name, lat, lon, trange in locations:
        px = int((lon + 180.0) / 360.0 * W)
        py = int((90.0 - lat) / 180.0 * H)
        _, _, sea_m, crust_cm, _ = calc_ocean_and_rotation(name, lat, lon, m_lat, m_lon, trange)
        draw.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(63, 185, 80, 255))
        label = f"{name.split(' ')[0]} ({sea_m:+.2f}m)" if trange > 0 else f"Neuötting (Kruste {crust_cm:+.1f}cm)"
        draw.text((px + 8, py - 6), label, fill=(255, 255, 255, 240))

    draw.rectangle([0, 0, W, 40], fill=(13, 17, 23, 215))
    draw.text((20, 13), "MIKA MEERES-, ERDROTATIONS- & MOND-GEZEITEN-KARTE | Blau = Flutberg (Zenit & Nadir) | Rot = Ebbe-Trog", fill=(88, 166, 255, 255))

    out_file = os.path.expanduser("~/mika_v2/mika_ocean_tide_map.png")
    img.save(out_file)
    print(f"\nGezeiten- & Erdrotations-Karte gespeichert unter: {out_file}")

if __name__ == "__main__":
    run_ocean_simulation()
