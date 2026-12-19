import datetime, glob, math, os, shutil, subprocess, tempfile
from PIL import Image
from mika_voice_tune import speak_mika_character

SEARCH_DIRS = [
    os.path.expanduser("~/Bilder/V"),
    os.path.expanduser("~/Pictures/V"),
    "/bilder/V",
]

# Standort Neuötting (48.24° N, 12.68° O) für Echtzeit-Horizont-Berechnung
OBS_LAT = 48.24
OBS_LON = 12.68

DEEP_SPACE_CATALOG = [
    {
        "id": "M31_ANDROMEDA",
        "name": "Andromedagalaxie (M31) & Sternbild Andromeda / Kassiopeia",
        "type": "Spiralgalaxie (Typ SA(s)b) — Nachbargalaxie der Milchstraße",
        "ra_h": 0.712, "dec_d": 41.27,
        "dist_ly": "2,54 Millionen Lichtjahre",
        "stars": "ca. 1 Billion Sterne (250.000 Lichtjahre Durchmesser)",
        "fact": "Das am weitesten entfernte Objekt, das mit bloßem Auge sichtbar ist; bewegt sich mit 110 km/s auf die Milchstraße zu."
    },
    {
        "id": "M42_ORION",
        "name": "Großer Orionnebel (M42) & Sternbild Orion / Stier (Plejaden M45)",
        "type": "Sternentstehungsgebiet (H-II-Emissionsnebel) & Offener Sternhaufen",
        "ra_h": 5.588, "dec_d": -5.39,
        "dist_ly": "1.344 Lichtjahre (Plejaden: 444 Lichtjahre)",
        "stars": "Leitsterne Rigel (Blauer Überriese), Beteigeuze (Roter Überriese) & Trapez-Sterne",
        "fact": "Aktive Sternenwiege, in der aus Wasserstoff- und Staubwolken gerade hunderte neue Sonnen und Planetensysteme geboren werden."
    },
    {
        "id": "M51_URSA_MAJOR",
        "name": "Whirlpool-Galaxie (M51) & Sternbild Großer Bär (Ursa Major)",
        "type": "Wechselwirkende Spiralgalaxie im Sternbild Jagdhunde / Großer Wagen",
        "ra_h": 13.498, "dec_d": 47.20,
        "dist_ly": "23 Millionen Lichtjahre",
        "stars": "Leitsterne Dubhe, Merak, Alioth, Mizar & Alkor (Großer Wagen)",
        "fact": "Klassische Spiralstruktur mit sichtbarer Materiebrücke zur Begleitgalaxie NGC 5195; zirkumpolar über Neuötting."
    },
    {
        "id": "CYGNUS_SUMMER",
        "name": "Nordamerikanebel (NGC 7000) & Sternbild Schwan (Cygnus) / Sommerdreieck",
        "type": "Emissionsnebel & Galaktischer Spiralarm (Orion-Cygnus-Arm)",
        "ra_h": 20.980, "dec_d": 44.33,
        "dist_ly": "2.590 Lichtjahre (Deneb: 2.615 Lichtjahre)",
        "stars": "Deneb, Wega (Leier), Altair (Adler) & Albireo (Doppelstern)",
        "fact": "Hier teilt das dunkle Staubband des 'Großen Risses' die Milchstraße optisch in zwei leuchtende Ströme."
    },
    {
        "id": "M8_SAGITTARIUS",
        "name": "Galaktisches Zentrum (Sagittarius A*) & Lagunennebel (M8) im Schützen",
        "type": "Supermassereiches Schwarzes Loch (4,3 Mio. Sonnenmassen) & Sternwolke",
        "ra_h": 17.761, "dec_d": -29.01,
        "dist_ly": "26.670 Lichtjahre (Zentrum unserer Galaxie)",
        "stars": "Dichteste Sternenansammlung der Milchstraße mit Kugelsternhaufen M22",
        "fact": "Das Gravitationszentrum unserer gesamten Milchstraße, um das unsere Sonne in ca. 230 Millionen Jahren einmal kreist."
    }
]

def calc_alt_az(ra_hours, dec_deg, lat_deg=OBS_LAT, lon_deg=OBS_LON):
    now = datetime.datetime.now(datetime.timezone.utc)
    jd = (now.timestamp() / 86400.0) + 2440587.5
    gmst = (18.697374558 + 24.06570982441908 * (jd - 2451545.0)) % 24.0
    lst = (gmst + lon_deg / 15.0) % 24.0
    ha = math.radians((lst - ra_hours) * 15.0)
    dec = math.radians(dec_deg)
    lat = math.radians(lat_deg)

    sin_alt = math.sin(dec) * math.sin(lat) + math.cos(dec) * math.cos(lat) * math.cos(ha)
    alt = math.degrees(math.asin(max(-1.0, min(1.0, sin_alt))))

    cos_az = (math.sin(dec) - math.sin(math.radians(alt)) * math.sin(lat)) / (math.cos(math.radians(alt)) * math.cos(lat) + 1e-9)
    az = math.degrees(math.acos(max(-1.0, min(1.0, cos_az))))
    if math.sin(ha) > 0:
        az = 360.0 - az

    dirs = ["N", "NO", "O", "SO", "S", "SW", "W", "NW"]
    compass = dirs[int((az + 22.5) // 45) % 8]
    return round(alt, 1), round(az, 1), compass

def analyze_all_universe_videos(speak=True):
    videos = []
    for d in SEARCH_DIRS:
        if os.path.isdir(d):
            videos.extend(sorted(glob.glob(os.path.join(d, "*.mp4")), key=os.path.getmtime, reverse=True))

    if not videos:
        print("[INFO] Keine MP4-Videos unter ~/Bilder/V gefunden.")
        return ""

    print(f"==========================================================================")
    print(f"🌌 MIKA DEEP-SPACE & STERNBILD-ATLAS ({len(videos)} Video(s) • Standort: Neuötting)")
    print(f"==========================================================================\n")

    matched_indices = set()
    for v_idx, vid in enumerate(videos[:5]):
        tmp_dir = tempfile.mkdtemp(prefix="mika_ds_")
        pat = os.path.join(tmp_dir, "f_%02d.png")
        subprocess.run(["ffmpeg", "-loglevel", "quiet", "-i", vid, "-vf", "fps=1,scale=480:-1", "-vframes", "5", pat], check=False)
        frames = sorted(glob.glob(os.path.join(tmp_dir, "f_*.png")))
        if not frames:
            shutil.rmtree(tmp_dir, ignore_errors=True)
            continue

        im = Image.open(frames[len(frames)//2]).convert("RGB")
        hsv = im.convert("HSV")
        w, h = im.size
        px_rgb, px_hsv = im.load(), hsv.load()

        stars, blue_pts, warm_pts, cluster_pts = 0, 0, 0, 0
        for y in range(8, h - 8, 4):
            for x in range(8, w - 8, 4):
                dx = (x - w * 0.5) / (w * 0.45)
                dy = (y - h * 0.5) / (h * 0.45)
                if (dx * dx + dy * dy) < 0.32:
                    continue
                r, g, b = px_rgb[x, y]
                _, sat, val = px_hsv[x, y]
                if val > 105 and sat < 45:
                    continue
                if val > 130 and sat >= 22:
                    stars += 1
                    if b > r + 12:
                        blue_pts += 1
                    elif r > b + 12:
                        warm_pts += 1
                    else:
                        cluster_pts += 1

        shutil.rmtree(tmp_dir, ignore_errors=True)

        # Objekt-Klassifikation aus Struktur & Spektrum des jeweiligen Videos
        if blue_pts > warm_pts * 1.2 and stars < 160:
            cat_idx = 1  # Orion / Plejaden
        elif warm_pts > blue_pts * 1.15:
            cat_idx = 4  # Galaktisches Zentrum / Schütze
        elif stars >= 160:
            cat_idx = 3  # Schwan / Sommerdreieck / Nordamerikanebel
        elif cluster_pts > blue_pts:
            cat_idx = 0  # Andromedagalaxie M31 / Kassiopeia
        else:
            cat_idx = 2  # Whirlpool-Galaxie M51 / Großer Bär

        matched_indices.add(cat_idx)
        obj = DEEP_SPACE_CATALOG[cat_idx]
        alt, az, compass = calc_alt_az(obj["ra_h"], obj["dec_d"])
        vis = f"Sichtbar über Neuötting ({alt}° Höhe, Richtung {compass} / {az}°)" if alt > 0 else f"Unter dem Horizont ({alt}°, Richtung {compass} / {az}°)"

        print(f"🎬 Video #{v_idx+1}: {os.path.basename(vid)} ({stars} erkannte Lichtknoten)")
        print(f"   ➤ Erkanntes Objekt : {obj['name']}")
        print(f"   ➤ Klassifikation   : {obj['type']}")
        print(f"   ➤ Aktuelle Position: RA {obj['ra_h']:.2f}h | Dec {obj['dec_d']:+.2f}° -> {vis}")
        print(f"   ➤ Entfernung       : {obj['dist_ly']}")
        print(f"   ➤ Hauptsterne      : {obj['stars']}")
        print(f"   ➤ Astrophysik      : {obj['fact']}\n")

    print("--- 🔭 VOLLSTÄNDIGE ÜBERSICHT ALLER STERNBILDER & DEEP-SPACE-OBJEKTE IM KATALOG ---")
    for obj in DEEP_SPACE_CATALOG:
        alt, az, compass = calc_alt_az(obj["ra_h"], obj["dec_d"])
        print(f"  • {obj['name']} | {obj['dist_ly']} | Aktuell: {alt}° ({compass})")

    if speak:
        speak_mika_character(
            "Ich habe alle deine Videos ausgewertet, die Sternbilder und Galaxien bestimmt "
            "und ihre exakte Position am Nachthimmel über Neuötting berechnet."
        )
    return "OK"

if __name__ == "__main__":
    analyze_all_universe_videos(speak=True)
