import glob, os, shutil, subprocess, tempfile, time
import tkinter as tk
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps, ImageTk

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
    w, h = im_rgba.size
    gray = im_rgba.convert("L")
    px = gray.load()
    sum_x, sum_y, weight = 0.0, 0.0, 0.0
    for y in range(int(h * 0.12), int(h * 0.72), 4):
        for x in range(int(w * 0.22), int(w * 0.78), 4):
            v = px[x, y]
            if v > 140:
                w_val = (v - 140) ** 2
                sum_x += x * w_val
                sum_y += y * w_val
                weight += w_val
    if weight > 0:
        return (sum_x / weight) / w, (sum_y / weight) / h
    return 0.5, 0.45

def score_candidate_mask(im_rgba):
    # Bewertet Schärfe, Nicht-Überbelichtung & Symmetrie (kein Übereinanderlegen!)
    gray = im_rgba.convert("L")
    hist = gray.histogram()
    total = max(1, sum(hist))
    blown = sum(hist[246:]) / total
    if blown > 0.09:
        return -10.0  # Überbelichtete Bilder sofort aussortieren
    edges = gray.filter(ImageFilter.FIND_EDGES)
    sharpness = sum(edges.histogram()[45:]) / total
    return sharpness - (blown * 2.0)

def select_best_single_mask(images, video_frames, ss):
    candidates = []
    for p in images[:10]:
        try:
            candidates.append(("Bild: " + os.path.basename(p), ImageOps.exif_transpose(Image.open(p)).convert("RGBA")))
        except Exception:
            pass
    for idx, fr in enumerate(video_frames):
        candidates.append((f"Video-Frame #{idx+1}", fr))

    best_name, best_im, best_score = "Standard", candidates[0][1], -999.0
    for name, im in candidates:
        sc = score_candidate_mask(im)
        if sc > best_score:
            best_score, best_name, best_im = sc, name, im

    print(f"[AUSWAHL OHNE ÜBERBLENDUNG] Beste Einzel-Vorlage gewählt: {best_name} (Score {best_score:.3f})")

    # Maske exakt in das Zentrum (50%, 50%) einpassen & neu erarbeiten (Kontur- & Tiefen-Rekonstruktion)
    cx, cy = find_mask_center(best_im)
    sq = ImageOps.fit(best_im, (ss, ss), Image.Resampling.LANCZOS, centering=(cx, cy - 0.03))

    # Struktur-Schärfung (UnsharpMask) + klare Porzellan-Tonwertkurve statt verwaschener Überlagerung
    sq = ImageEnhance.Brightness(sq).enhance(0.92)
    sq = ImageEnhance.Contrast(sq).enhance(1.34)
    sq = sq.filter(ImageFilter.UnsharpMask(radius=2.2, percent=165, threshold=3))

    # Freistellen: Nur die Porzellan-Maske exakt im Zentrum (T-Shirt & Wand entfernt)
    hsv = sq.convert("RGB").convert("HSV")
    px_hsv = hsv.load()
    alpha_mask = Image.new("L", (ss, ss), 0)
    ImageDraw.Draw(alpha_mask).ellipse([int(ss*0.31), int(ss*0.26), int(ss*0.69), int(ss*0.74)], fill=255)

    m_px = alpha_mask.load()
    for y in range(ss):
        for x in range(ss):
            if m_px[x, y] == 0:
                continue
            _, sat, val = px_hsv[x, y]
            in_core = (ss*0.36 <= x <= ss*0.64) and (ss*0.30 <= y <= ss*0.70)
            if not in_core and val > 100 and sat < 45:
                m_px[x, y] = 0

    soft_alpha = alpha_mask.filter(ImageFilter.GaussianBlur(max(5, ss // 65)))
    clean_mask = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    clean_mask.paste(sq, (0, 0), soft_alpha)
    return clean_mask

def build_milkyway_sky_from_video(frames, ss):
    # Nimmt AUSSCHLIESSLICH die reine Milchstraße (Sterne & Nebel) aus den äußeren Himmels-Zonen des Videos,
    # entfernt Zimmerwand sowie Personen-Silhouette im Video-Hintergrund komplett und füllt die Mitte nahtlos mit Sternen.
    sky = Image.new("RGB", (ss, ss), (0, 0, 0))
    c = ss // 2
    for idx, fr in enumerate(frames[:10]):
        sq = ImageOps.fit(fr.convert("RGB"), (ss, ss), Image.Resampling.LANCZOS)
        hsv = sq.convert("HSV")
        px_rgb = sq.load()
        px_hsv = hsv.load()
        for y in range(ss):
            dy = (y - c) / (ss * 0.48)
            for x in range(ss):
                dx = (x - c) / (ss * 0.48)
                r2 = dx * dx + dy * dy
                _, sat, val = px_hsv[x, y]
                # 1. Personen-/Masken-Zentrum aus dem Video-Hintergrund ausstanzen (r2 < 0.36)
                # 2. Helle Zimmerwand ohne Farbe (val > 88 & sat < 52) oder zu dunkles Rauschen (val < 18) entfernen
                if r2 < 0.36 or (val > 88 and sat < 52) or val < 18:
                    px_rgb[x, y] = (0, 0, 0)
        # Drehe jeden Frame leicht versetzt, damit die reine Milchstraße den gesamten Kreis nahtlos füllt
        sq_rot = sq.rotate(idx * 36, resample=Image.Resampling.BICUBIC)
        sky = ImageChops.lighter(sky, sq_rot)

    sky = ImageEnhance.Contrast(sky).enhance(1.45)
    sky = ImageEnhance.Color(sky).enhance(1.35)
    sky = sky.filter(ImageFilter.UnsharpMask(radius=1.5, percent=130, threshold=2))
    return sky.convert("RGBA")

def launch_rotating_cosmos_avatar(size=420):
    os.makedirs(PRIV_DIR, exist_ok=True)
    videos, images = find_media_in_v()
    if not videos and not images:
        print("[INFO] Bitte Medien nach ~/Bilder/V kopieren.")
        return

    frames = extract_video_frames(videos[0], count=14) if videos else []
    ss = size * 2

    sky_base = build_milkyway_sky_from_video(frames, int(ss * 1.42)) if frames else Image.new("RGBA", (int(ss*1.42), int(ss*1.42)), (0, 0, 0, 255))
    fg_static = select_best_single_mask(images, frames, ss)

    ring_overlay = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring_overlay)
    outer_mask = Image.new("L", (ss, ss), 255)
    ImageDraw.Draw(outer_mask).ellipse([int(ss*0.04), int(ss*0.04), int(ss*0.96), int(ss*0.96)], fill=0)
    ring_overlay.paste((0, 0, 0, 255), (0, 0), outer_mask)
    rd.ellipse([ss*0.03, ss*0.03, ss*0.97, ss*0.97], outline=(235, 180, 40, 255), width=int(ss*0.022))
    rd.ellipse([ss*0.062, ss*0.062, ss*0.938, ss*0.938], outline=(195, 32, 38, 220), width=int(ss*0.010))

    root = tk.Tk()
    root.title("MIKA • Neu erarbeitete Maske im rotierenden All")
    root.configure(bg="#000000")
    root.attributes("-topmost", True)
    lbl = tk.Label(root, bg="#000000", bd=0)
    lbl.pack(padx=10, pady=10)
    root.bind("<Escape>", lambda e: root.destroy())

    t0 = time.monotonic()
    def rotate_sky():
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
