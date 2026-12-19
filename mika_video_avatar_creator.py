import glob, math, os, shutil, subprocess, tempfile, time
import tkinter as tk
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps, ImageTk
from mika_voice_tune import speak_mika_character

REPO_DIR = os.path.expanduser("~/mika_v2")
PRIV_DIR = os.path.join(REPO_DIR, "private_mask")
OUT_STATIC = os.path.join(PRIV_DIR, "mika_user_avatar.png")

VIDEO_EXTS = (".mp4", ".mkv", ".mov", ".webm", ".avi", ".m4v")
IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".webp")
SEARCH_DIRS = [
    os.path.expanduser("~/Bilder/V"),
    os.path.expanduser("~/Pictures/V"),
    "/bilder/V",
]

CAMERA_ADVICE = (
    "=== 📸 WAS MIKA FÜR EIN NOCH PERFEKTERES BILD BRAUCHT ===\n"
    "  1. Feste Kamera-Position (Stativ/Ablage): So bleibt die Maske exakt im Zentrum (50%/50%),\n"
    "     während sich nur dein Homeplanetarium dahinter dreht.\n"
    "  2. Kein Blitz & sanftes Seitenlicht: Verhindert weiße Überbelichtung auf der Porzellan-Maske\n"
    "     und erhält alle feinen Linien und Wangenschatten.\n"
    "  3. 8–10 Sekunden ruhige Projektor-Drehung im dunklen Raum: Liefert die volle Milchstraßen-Karte.\n"
    "  4. Ca. 1,3 m Abstand: Maske exakt mittig, Gurkenick-Shirt harmonisch darunter im Siegelring."
)

def find_media_in_v():
    videos, images = [], []
    for d in SEARCH_DIRS:
        if os.path.isdir(d):
            for f in sorted(glob.glob(os.path.join(d, "*")), key=os.path.getmtime, reverse=True):
                low = f.lower()
                if low.endswith(VIDEO_EXTS):
                    videos.append(f)
                elif low.endswith(IMAGE_EXTS):
                    images.append(f)
    return videos, images

def extract_video_frames(video_path, count=16):
    if not shutil.which("ffmpeg"):
        return []
    tmp_dir = tempfile.mkdtemp(prefix="mika_v_")
    pattern = os.path.join(tmp_dir, "f_%03d.png")
    subprocess.run(
        ["ffmpeg", "-loglevel", "quiet", "-i", video_path, "-vf", "fps=2,scale=1280:-1", "-vframes", str(count), pattern],
        check=False
    )
    paths = sorted(glob.glob(os.path.join(tmp_dir, "f_*.png")))
    imgs = [Image.open(p).convert("RGBA") for p in paths]
    shutil.rmtree(tmp_dir, ignore_errors=True)
    return imgs

def find_mask_center(im_rgba):
    # Findet den Schwerpunkt der hellen Porzellan-Maske im oberen/mittleren Bereich für exakte Zentrierung
    w, h = im_rgba.size
    gray = im_rgba.convert("L")
    px = gray.load()
    sum_x, sum_y, weight = 0.0, 0.0, 0.0
    for y in range(int(h * 0.12), int(h * 0.72), 4):
        for x in range(int(w * 0.22), int(w * 0.78), 4):
            v = px[x, y]
            if v > 145:
                w_val = (v - 145) ** 2
                sum_x += x * w_val
                sum_y += y * w_val
                weight += w_val
    if weight > 0:
        return (sum_x / weight) / w, (sum_y / weight) / h
    return 0.5, 0.45

def build_milkyway_sky_from_video(frames, ss):
    # Kombiniert mehrere Video-Frames (Maximum-Sternen-Projektion) & setzt Wand-Helligkeit auf Tiefschwarz #000000
    sky = Image.new("RGB", (ss, ss), (0, 0, 0))
    for fr in frames[:8]:
        sq = ImageOps.fit(fr.convert("RGB"), (ss, ss), Image.Resampling.LANCZOS)
        # Entferne helle Zimmerwand-Bereiche, bewahre aber leuchtende Milchstraßen-Sterne & Nebel
        hsv = sq.convert("HSV")
        px_rgb = sq.load()
        px_hsv = hsv.load()
        for y in range(0, ss, 2):
            for x in range(0, ss, 2):
                _, sat, val = px_hsv[x, y]
                # Helle Wand ohne Farbe -> schwarz; feine farbige Nebel & scharfe Sternpunkte behalten
                if val > 95 and sat < 48:
                    px_rgb[x, y] = (0, 0, 0)
                    if x + 1 < ss: px_rgb[x + 1, y] = (0, 0, 0)
                    if y + 1 < ss: px_rgb[x, y + 1] = (0, 0, 0)
        sky = ImageChops.lighter(sky, sq)

    sky = ImageEnhance.Contrast(sky).enhance(1.35)
    sky = ImageEnhance.Color(sky).enhance(1.30)
    return sky.convert("RGBA")

def prepare_centered_foreground(frames, ref_images, ss):
    # Wähle den blitzfreien Haupt-Frame
    main_fr = frames[len(frames)//2]
    for fr in frames:
        hist = fr.convert("L").histogram()
        if (sum(hist[248:]) / max(1, sum(hist))) < 0.08:
            main_fr = fr
            break

    cx, cy = find_mask_center(main_fr)
    # Zentriere die Maske exakt auf die Mitte (0.5, 0.46) & skaliere sauber mit Lanczos hoch
    fg = ImageOps.fit(main_fr, (ss, ss), Image.Resampling.LANCZOS, centering=(cx, cy - 0.04))

    # Überbelichtungs-Korrektur: Nutze die Referenzbilder für sattere, nicht-ausgebrannte Porzellan-Details
    fg = ImageEnhance.Brightness(fg).enhance(0.90)
    fg = ImageEnhance.Contrast(fg).enhance(1.28)
    fg = ImageEnhance.Sharpness(fg).enhance(1.42)
    if ref_images:
        try:
            ref = ImageOps.exif_transpose(Image.open(ref_images[0])).convert("RGBA")
            ref_cx, ref_cy = find_mask_center(ref)
            ref_sq = ImageOps.fit(ref, (ss, ss), Image.Resampling.LANCZOS, centering=(ref_cx, ref_cy))
            ref_sq = ImageEnhance.Brightness(ref_sq).enhance(0.86)
            ref_sq = ImageEnhance.Contrast(ref_sq).enhance(1.32)
            # Mischt 22% der Referenz-Zeichnung in die Maskenmitte gegen Überbelichtung
            fg = Image.blend(fg, ref_sq, 0.22)
        except Exception:
            pass

    # 1. Gurkenick-T-Shirt einmal sauber ausschneiden und im privaten Archiv abheften
    shirt_crop = fg.crop((int(ss*0.18), int(ss*0.56), int(ss*0.82), int(ss*0.98)))
    shirt_crop.save(os.path.join(PRIV_DIR, "archiv_gurkenick_shirt.png"), "PNG")

    # 2. Freistell-Maske: Nur die Porzellan-Maske exakt im Zentrum (50%, 50%), T-Shirt beiseitegelegt
    hsv = fg.convert("RGB").convert("HSV")
    px_hsv = hsv.load()
    alpha_mask = Image.new("L", (ss, ss), 0)
    ImageDraw.Draw(alpha_mask).ellipse([int(ss*0.31), int(ss*0.26), int(ss*0.69), int(ss*0.74)], fill=255)

    m_px = alpha_mask.load()
    for y in range(ss):
        for x in range(ss):
            if m_px[x, y] == 0:
                continue
            _, sat, val = px_hsv[x, y]
            in_mask_core = (ss*0.36 <= x <= ss*0.64) and (ss*0.30 <= y <= ss*0.70)
            if not in_mask_core and val > 100 and sat < 45:
                m_px[x, y] = 0

    soft_alpha = alpha_mask.filter(ImageFilter.GaussianBlur(max(6, ss // 55)))
    fg_clean = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    fg_clean.paste(fg, (0, 0), soft_alpha)
    return fg_clean

def launch_rotating_cosmos_avatar(size=420):
    os.makedirs(PRIV_DIR, exist_ok=True)
    videos, ref_images = find_media_in_v()
    print(CAMERA_ADVICE)

    if not videos:
        print("[INFO] Kein Video unter ~/Bilder/V gefunden.")
        return

    frames = extract_video_frames(videos[0], count=14)
    if not frames:
        return

    ss = size * 2
    sky_base = build_milkyway_sky_from_video(frames, int(ss * 1.42))
    fg_static = prepare_centered_foreground(frames, ref_images, ss)

    # Ring-Overlay vorbereiten (Gold & Karmesin auf tiefem Schwarz)
    ring_overlay = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring_overlay)
    # Äußerer schwarzer Beschnitt außerhalb des Rings
    outer_mask = Image.new("L", (ss, ss), 255)
    ImageDraw.Draw(outer_mask).ellipse([int(ss*0.04), int(ss*0.04), int(ss*0.96), int(ss*0.96)], fill=0)
    ring_overlay.paste((0, 0, 0, 255), (0, 0), outer_mask)
    rd.ellipse([ss*0.03, ss*0.03, ss*0.97, ss*0.97], outline=(235, 180, 40, 255), width=int(ss*0.022))
    rd.ellipse([ss*0.062, ss*0.062, ss*0.938, ss*0.938], outline=(195, 32, 38, 220), width=int(ss*0.010))

    # Speichere zusätzlich ein hochskaliertes Einzelbild für sofortige Vorschau
    crop_off = (sky_base.width - ss) // 2
    first_comp = Image.new("RGBA", (ss, ss), (0, 0, 0, 255))
    first_comp.alpha_composite(sky_base.crop((crop_off, crop_off, crop_off + ss, crop_off + ss)))
    first_comp.alpha_composite(fg_static)
    first_comp.alpha_composite(ring_overlay)
    first_comp.resize((size, size), Image.Resampling.LANCZOS).save(OUT_STATIC, "PNG")

    speak_mika_character(
        "Ich habe deine Maske exakt in das Zentrum gesetzt, hochskaliert und gegen Überbelichtung geschärft. "
        "Hinter dir dreht sich jetzt ruhig deine echte Milchstraße aus dem Video. "
        "Für ein noch perfekteres Ergebnis halte die Kamera beim nächsten Video ganz ruhig im dunklen Raum ohne Blitz."
    )

    root = tk.Tk()
    root.title("Gurkenick • Statische Maske im rotierenden All")
    root.configure(bg="#000000")
    root.attributes("-topmost", True)
    lbl = tk.Label(root, bg="#000000", bd=0)
    lbl.pack(padx=10, pady=10)
    root.bind("<Escape>", lambda e: root.destroy())

    t0 = time.monotonic()
    def rotate_sky():
        # Sanfte Projektor-Drehung (ca. 6 Grad pro Sekunde), während die Maske im Zentrum völlig statisch steht!
        angle = ((time.monotonic() - t0) * 6.0) % 360.0
        rot_sky = sky_base.rotate(angle, resample=Image.Resampling.BICUBIC)
        off = (rot_sky.width - ss) // 2
        sky_view = rot_sky.crop((off, off, off + ss, off + ss))

        frame_comp = Image.new("RGBA", (ss, ss), (0, 0, 0, 255))
        frame_comp.alpha_composite(sky_view)
        frame_comp.alpha_composite(fg_static)
        frame_comp.alpha_composite(ring_overlay)

        disp = frame_comp.resize((size, size), Image.Resampling.BILINEAR)
        tk_img = ImageTk.PhotoImage(disp)
        lbl.configure(image=tk_img)
        lbl.image = tk_img
        root.after(65, rotate_sky)

    rotate_sky()
    root.mainloop()

if __name__ == "__main__":
    launch_rotating_cosmos_avatar(420)
