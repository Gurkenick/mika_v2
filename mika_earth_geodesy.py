import math
import os
from PIL import Image, ImageDraw

# WGS84-Referenzellipsoid (offizielle Erdvermessung)
WGS84_A = 6378137.0          # Äquatorradius in Metern
WGS84_B = 6356752.314245     # Polradius in Metern (21,38 km Abplattung!)
WGS84_F = 1 / 298.257223563  # Abplattung

def vincenty_distance_m(lat1, lon1, lat2, lon2):
    """Exakte geodätische Distanz auf dem abgeplatteten WGS84-Ellipsoid (in Metern)."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    L = math.radians(lon2 - lon1)
    U1 = math.atan((1 - WGS84_F) * math.tan(phi1))
    U2 = math.atan((1 - WGS84_F) * math.tan(phi2))
    sinU1, cosU1 = math.sin(U1), math.cos(U1)
    sinU2, cosU2 = math.sin(U2), math.cos(U2)

    lam = L
    for _ in range(100):
        sinLam, cosLam = math.sin(lam), math.cos(lam)
        sinSigma = math.sqrt((cosU2 * sinLam) ** 2 + (cosU1 * sinU2 - sinU1 * cosU2 * cosLam) ** 2)
        if sinSigma == 0:
            return 0.0
        cosSigma = sinU1 * sinU2 + cosU1 * cosU2 * cosLam
        sigma = math.atan2(sinSigma, cosSigma)
        sinAlpha = cosU1 * cosU2 * sinLam / sinSigma
        cosSqAlpha = 1 - sinAlpha ** 2
        cos2SigmaM = cosSigma - 2 * sinU1 * sinU2 / cosSqAlpha if cosSqAlpha != 0 else 0
        C = WGS84_F / 16 * cosSqAlpha * (4 + WGS84_F * (4 - 3 * cosSqAlpha))
        lam_prev = lam
        lam = L + (1 - C) * WGS84_F * sinAlpha * (sigma + C * sinSigma * (cos2SigmaM + C * cosSigma * (-1 + 2 * cos2SigmaM ** 2)))
        if abs(lam - lam_prev) < 1e-12:
            break

    uSq = cosSqAlpha * (WGS84_A ** 2 - WGS84_B ** 2) / (WGS84_B ** 2)
    A = 1 + uSq / 16384 * (4096 + uSq * (-768 + uSq * (320 - 175 * uSq)))
    B = uSq / 1024 * (256 + uSq * (-128 + uSq * (74 - 47 * uSq)))
    deltaSigma = B * sinSigma * (cos2SigmaM + B / 4 * (cosSigma * (-1 + 2 * cos2SigmaM ** 2) - B / 6 * cos2SigmaM * (-3 + 4 * sinSigma ** 2) * (-3 + 4 * cos2SigmaM ** 2)))
    return WGS84_B * A * (sigma - deltaSigma)

def sphere_distance_m(lat1, lon1, lat2, lon2):
    """Einfache Kugel-Näherung (R = 6371 km) zum Vergleich."""
    R = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))

def great_circle_points(lat1, lon1, lat2, lon2, steps=80):
    """Berechnet die gekrümmte Geodäte (Großkreis) über der Weltkarte."""
    p1, l1 = math.radians(lat1), math.radians(lon1)
    p2, l2 = math.radians(lat2), math.radians(lon2)
    d = 2 * math.asin(math.sqrt(math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin((l2 - l1) / 2) ** 2))
    if d == 0:
        return [(lat1, lon1)]
    pts = []
    for i in range(steps + 1):
        f = i / steps
        A = math.sin((1 - f) * d) / math.sin(d)
        B = math.sin(f * d) / math.sin(d)
        x = A * math.cos(p1) * math.cos(l1) + B * math.cos(p2) * math.cos(l2)
        y = A * math.cos(p1) * math.sin(l1) + B * math.cos(p2) * math.sin(l2)
        z = A * math.sin(p1) + B * math.sin(p2)
        lat = math.degrees(math.atan2(z, math.sqrt(x ** 2 + y ** 2)))
        lon = math.degrees(math.atan2(y, x))
        pts.append((lat, lon))
    return pts

def latlon_to_xy(lat, lon, w, h):
    x = int((lon + 180.0) / 360.0 * w)
    y = int((90.0 - lat) / 180.0 * h)
    return x, y

def run_earth_survey():
    W, H = 1600, 800
    bg_path = os.path.expanduser("~/mika_v2/earth_bluemarble.jpg")
    if os.path.exists(bg_path):
        img = Image.open(bg_path).convert("RGB").resize((W, H))
    else:
        img = Image.new("RGB", (W, H), (10, 18, 28))

    draw = ImageDraw.Draw(img, "RGBA")

    # 1. Geodätisches WGS84-Gradnetz (alle 15° Längengrad = 1 Zeitzone, alle 15° Breitengrad)
    for lon in range(-180, 181, 15):
        x, _ = latlon_to_xy(0, lon, W, H)
        color = (63, 185, 80, 130) if lon == 0 else (88, 166, 255, 65)
        draw.line([(x, 0), (x, H)], fill=color, width=2 if lon == 0 else 1)
    for lat in range(-75, 76, 15):
        _, y = latlon_to_xy(lat, 0, W, H)
        color = (248, 81, 73, 150) if lat == 0 else (88, 166, 255, 65)
        draw.line([(0, y), (W, y)], fill=color, width=2 if lat == 0 else 1)

    # 2. Vermessungspunkte ab Neuötting (Heimat-Referenzpunkt)
    origin = ("Neuötting (Ref)", 48.24, 12.68)
    targets = [
        ("Leipzig (Bahn-Ziel)",   51.34,  12.37, (88, 166, 255, 230)),
        ("Athen (Flug-Ziel)",     37.98,  23.73, (210, 168, 255, 230)),
        ("New York (Transatl.)",  40.71, -74.01, (63, 185, 80, 230)),
        ("Tokio (Fernost)",       35.68, 139.69, (255, 190, 60, 230)),
        ("Kapstadt (Südhalbk.)", -33.92,  18.42, (255, 110, 110, 230)),
    ]

    print("=== MIKA VIRTUELLE WGS84-ERDVERMESSUNG (AB NEUÖTTING) ===\n")
    ox, oy = latlon_to_xy(origin[1], origin[2], W, H)

    # Triangulations-Dreieck Neuötting <-> Athen <-> Kapstadt einzeichnen
    ax, ay = latlon_to_xy(37.98, 23.73, W, H)
    kx, ky = latlon_to_xy(-33.92, 18.42, W, H)
    draw.polygon([(ox, oy), (ax, ay), (kx, ky)], fill=(63, 185, 80, 35), outline=(63, 185, 80, 160))

    for name, lat, lon, col in targets:
        d_wgs = vincenty_distance_m(origin[1], origin[2], lat, lon)
        d_sph = sphere_distance_m(origin[1], origin[2], lat, lon)
        diff_m = d_wgs - d_sph
        lam_geo = round(d_wgs / d_sph, 6)

        print(f"{name:22s} | WGS84: {d_wgs/1000:8.2f} km | Kugel-Abw.: {diff_m:+7.1f} m | λ_geo={lam_geo}")

        # Gekrümmte Geodäte über die Karte legen
        pts = great_circle_points(origin[1], origin[2], lat, lon, steps=90)
        xy_pts = [latlon_to_xy(plat, plon, W, H) for plat, plon in pts]
        for i in range(len(xy_pts) - 1):
            if abs(xy_pts[i][0] - xy_pts[i + 1][0]) < W // 2:
                draw.line([xy_pts[i], xy_pts[i + 1]], fill=col, width=3)

        tx, ty = latlon_to_xy(lat, lon, W, H)
        draw.ellipse([tx - 6, ty - 6, tx + 6, ty + 6], fill=col, outline=(255, 255, 255, 255))
        draw.text((tx + 10, ty - 8), f"{name} ({d_wgs/1000:.0f} km)", fill=(255, 255, 255, 240))

    # Heimatpunkt Neuötting markieren
    draw.ellipse([ox - 8, oy - 8, ox + 8, oy + 8], fill=(255, 50, 50, 255), outline=(255, 255, 255, 255))
    draw.text((ox + 12, oy - 12), "NEUÖTTING (48.24°N, 12.68°E)", fill=(63, 185, 80, 255))

    # HUD-Banner oben
    draw.rectangle([0, 0, W, 42], fill=(13, 17, 23, 210))
    draw.text((20, 14), "MIKA WGS84 VIRTUELLE ERDVERMESSUNG | Äquator: 6378.14 km | Pol: 6356.75 km (Abplattung: 21.38 km) | Triangulation & Großkreise", fill=(63, 185, 80, 255))

    out_path = os.path.expanduser("~/mika_v2/mika_earth_survey.png")
    img.save(out_path)
    print(f"\nKarten-Overlay gespeichert unter: {out_path}")

if __name__ == "__main__":
    run_earth_survey()
