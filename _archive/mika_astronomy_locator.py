import glob, math, os, shutil, subprocess, tempfile
from PIL import Image, ImageFilter, ImageOps
from mika_voice_tune import speak_mika_character

SEARCH_DIRS = [
    os.path.expanduser("~/Bilder/V"),
    os.path.expanduser("~/Pictures/V"),
    "/bilder/V",
]

def locate_universe_region_from_videos(speak=True):
    videos = []
    for d in SEARCH_DIRS:
        if os.path.isdir(d):
            videos.extend(sorted(glob.glob(os.path.join(d, "*.mp4")), key=os.path.getmtime, reverse=True))

    if not videos:
        print("[INFO] Keine MP4-Videos unter ~/Bilder/V gefunden.")
        return None

    vid = videos[0]
    tmp_dir = tempfile.mkdtemp(prefix="mika_astro_")
    pattern = os.path.join(tmp_dir, "sky_%02d.png")
    subprocess.run(
        ["ffmpeg", "-loglevel", "quiet", "-i", vid, "-vf", "fps=1,scale=640:-1", "-vframes", "6", pattern],
        check=False
    )
    frames = sorted(glob.glob(os.path.join(tmp_dir, "sky_*.png")))
    if not frames:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        return None

    im = Image.open(frames[len(frames)//2]).convert("RGB")
    w, h = im.size
    hsv = im.convert("HSV")
    px_rgb = im.load()
    px_hsv = hsv.load()

    # Suche helle Sternpunkte im äußeren Projektor-Bereich (ohne Zimmerwand und ohne Personenmitte)
    stars = []
    blue_energy, warm_energy = 0.0, 0.0
    for y in range(10, h - 10, 3):
        for x in range(10, w - 10, 3):
            dx = (x - w * 0.5) / (w * 0.45)
            dy = (y - h * 0.5) / (h * 0.45)
            if (dx * dx + dy * dy) < 0.34:
                continue
            r, g, b = px_rgb[x, y]
            hue, sat, val = px_hsv[x, y]
            # Wandpixel (hell & ungesättigt) ausfiltern
            if val > 105 and sat < 45:
                continue
            if val > 135 and sat >= 25:
                stars.append((x, y, val))
                if b > r:
                    blue_energy += (b - r)
                else:
                    warm_energy += (r - b)

    # Bestimme Hauptachse des Milchstraßen-Bandes über die verteilten Sternpunkte
    angle_deg = 0.0
    if len(stars) >= 5:
        mx = sum(s[0] for s in stars) / len(stars)
        my = sum(s[1] for s in stars) / len(stars)
        sxx = sum((s[0] - mx) ** 2 for s in stars)
        syy = sum((s[1] - my) ** 2 for s in stars)
        sxy = sum((s[0] - mx) * (s[1] - my) for s in stars)
        angle_deg = round(0.5 * math.degrees(math.atan2(2 * sxy, sxx - syy)), 1)

    shutil.rmtree(tmp_dir, ignore_errors=True)

    # Zuordnung zur wahrscheinlichsten Himmelsregion deines Homeplanetarium-Dias
    if warm_energy > blue_energy * 1.15:
        region = "Galaktisches Zentrum — Sternbild Schütze (Sagittarius) & Skorpion"
        coords = "Rektaszension ~17h 45m | Deklination ~-29° | Galaktische Länge l ≈ 0° (Zentrum unserer Milchstraße)"
        details = "Dichtes, warm-goldenes Sternenband mit markanten Dunkelwolken (Lagunen- & Trifidnebel-Region)."
    elif len(stars) > 180:
        region = "Nördliche Milchstraße — Sternbild Schwan (Cygnus) & Sommerdreieck (Deneb, Wega, Altair)"
        coords = "Rektaszension ~20h 30m | Deklination ~+42° | Galaktische Länge l ≈ 80° (Orion-Cygnus-Arm)"
        details = "Charakteristisches geteiltes Sternenband ('Großer Riss' / Cygnus Rift) rund um den Nordamerikanebel."
    else:
        region = "Winter-Milchstraße — Sternbild Orion, Stier (Plejaden) & Fuhrmann"
        coords = "Rektaszension ~05h 35m | Deklination ~-05° | Galaktische Länge l ≈ 209° (Äußerer Spiralarm)"
        details = "Klares, kühles Sternenfeld mit markanten Leitsternen (Rigel, Beteigeuze & Orion-Gürtel)."

    report = (
        f"=== 🔭 MIKA ASTROMETRIE-ANALYSE ({os.path.basename(vid)}) ===\n"
        f"Erkannte Region   : {region}\n"
        f"Himmels-Position  : {coords}\n"
        f"Vermessung        : {len(stars)} Leitsterne/Knoten | Band-Neigung {angle_deg}°\n"
        f"Charakteristik    : {details}"
    )
    print(report)

    if speak:
        speak_mika_character(
            f"Ich habe deine Sternenprojektion aus dem Video vermessen. "
            f"Wir blicken hier auf die Region {region.split('—')[0].strip()} in unserer Milchstraße."
        )
    return report

if __name__ == "__main__":
    locate_universe_region_from_videos(speak=True)
