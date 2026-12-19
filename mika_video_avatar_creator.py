import glob, math, os, random, shutil, subprocess, tempfile
import tkinter as tk
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps, ImageTk

REPO_DIR = os.path.expanduser("~/mika_v2")
PRIV_DIR = os.path.join(REPO_DIR, "private_mask")
OUT_AVATAR = os.path.join(PRIV_DIR, "mika_user_avatar.png")

VIDEO_EXTS = (".mp4", ".mkv", ".mov", ".webm", ".avi", ".m4v")
SEARCH_DIRS = [
    os.path.expanduser("~/Bilder/V"),
    os.path.expanduser("~/Pictures/V"),
    "/bilder/V",
]

def find_video_in_v():
    for d in SEARCH_DIRS:
        if os.path.isdir(d):
            for f in sorted(glob.glob(os.path.join(d, "*")), key=os.path.getmtime, reverse=True):
                if f.lower().endswith(VIDEO_EXTS):
                    return f
    return None

def extract_best_flashfree_frame(video_path):
    if not shutil.which("ffmpeg"):
        return None
    tmp_dir = tempfile.mkdtemp(prefix="mika_vid_")
    pattern = os.path.join(tmp_dir, "frame_%03d.png")
    subprocess.run(
        ["ffmpeg", "-loglevel", "quiet", "-i", video_path, "-vf", "fps=2,scale=960:-1", "-vframes", "12", pattern],
        check=False
    )
    frames = sorted(glob.glob(os.path.join(tmp_dir, "frame_*.png")))
    if not frames:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        return None

    best_frame = None
    best_score = -1.0
    for fp in frames:
        im = Image.open(fp).convert("L")
        hist = im.histogram()
        total_px = max(1, sum(hist))
        if (sum(hist[245:]) / total_px) > 0.14:
            continue
        edges = im.filter(ImageFilter.FIND_EDGES)
        edge_energy = sum(edges.histogram()[40:]) / total_px
        if edge_energy > best_score:
            best_score = edge_energy
            best_frame = Image.open(fp).convert("RGBA")

    if best_frame is None:
        best_frame = Image.open(frames[len(frames)//2]).convert("RGBA")

    shutil.rmtree(tmp_dir, ignore_errors=True)
    return best_frame

def build_deep_space_backdrop(ss):
    space = Image.new("RGBA", (ss, ss), (0, 0, 0, 255))
    # Feiner, weit entfernter Nebel-Schleier im tiefen All
    nebula = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    nd = ImageDraw.Draw(nebula)
    nd.ellipse([int(ss*0.12), int(ss*0.18), int(ss*0.88), int(ss*0.72)], fill=(18, 36, 68, 55))
    nd.ellipse([int(ss*0.24), int(ss*0.14), int(ss*0.76), int(ss*0.54)], fill=(56, 189, 248, 32))
    nebula = nebula.filter(ImageFilter.GaussianBlur(int(ss * 0.06)))
    space = Image.alpha_composite(space, nebula)

    # Feine, ruhige Sterne im tiefschwarzen All (deterministischer Seed für Ruhe)
    rng = random.Random(42)
    sd = ImageDraw.Draw(space)
    for _ in range(95):
        sx = rng.randint(int(ss*0.08), int(ss*0.92))
        sy = rng.randint(int(ss*0.08), int(ss*0.92))
        sr = rng.choice([1, 1, 2])
        alpha = rng.randint(90, 220)
        sd.ellipse([sx-sr, sy-sr, sx+sr, sy+sr], fill=(226, 238, 255, alpha))
    return space

def isolate_body_and_highlight_mask(im_rgba):
    w, h = im_rgba.size
    hsv = im_rgba.convert("RGB").convert("HSV")
    px_hsv = hsv.load()

    # 1. Weiche Körper- & Kopf-Silhouette freistellen (wandlos im All schwebend)
    body_mask = Image.new("L", (w, h), 0)
    bd = ImageDraw.Draw(body_mask)
    # Kopf/Maske (oben) + Schultern/Oberkörper mit Gurkenick-Shirt (unten)
    bd.ellipse([int(w*0.33), int(h*0.16), int(w*0.67), int(h*0.54)], fill=255)
    bd.ellipse([int(w*0.21), int(h*0.44), int(w*0.79), int(h*0.95)], fill=255)

    m_px = body_mask.load()
    for y in range(h):
        for x in range(w):
            if m_px[x, y] == 0:
                continue
            _, sat, val = px_hsv[x, y]
            # Helle Zimmerwand am Rand komplett entfernen
            in_center = (w*0.37 <= x <= w*0.63) and (h*0.20 <= y <= h*0.85)
            if not in_center and val > 105 and sat < 45:
                m_px[x, y] = 0

    soft_body_mask = body_mask.filter(ImageFilter.GaussianBlur(max(8, w // 48)))

    # 2. Maske im Vordergrund gezielt brillant hervorheben (Schärfe, Licht & Kontrast)
    mask_focus = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask_focus).ellipse([int(w*0.34), int(h*0.17), int(w*0.66), int(h*0.52)], fill=255)
    mask_focus = mask_focus.filter(ImageFilter.GaussianBlur(max(10, w // 36)))

    bright_mask_layer = ImageEnhance.Contrast(im_rgba).enhance(1.36)
    bright_mask_layer = ImageEnhance.Brightness(bright_mask_layer).enhance(1.12)
    bright_mask_layer = ImageEnhance.Sharpness(bright_mask_layer).enhance(1.38)

    highlighted = Image.composite(bright_mask_layer, im_rgba, mask_focus)
    return highlighted, soft_body_mask

def create_user_avatar_from_video(size=360):
    os.makedirs(PRIV_DIR, exist_ok=True)
    vid_path = find_video_in_v()
    if not vid_path:
        print("[INFO] Kein Video unter ~/Bilder/V gefunden.")
        return None

    frame = extract_best_flashfree_frame(vid_path)
    if frame is None:
        return None

    ss = size * 3
    av = ImageOps.fit(frame, (ss, ss), Image.Resampling.LANCZOS, centering=(0.5, 0.47))
    av = ImageEnhance.Color(av).enhance(1.22)

    person_img, person_mask = isolate_body_and_highlight_mask(av)

    # 1. Tiefschwarzes Weltall als Basis
    canvas = build_deep_space_backdrop(ss)

    # 2. Sanfter kosmischer Licht-Halo hinter der Maske, damit sie im Vordergrund strahlt
    halo = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    ImageDraw.Draw(halo).ellipse([int(ss*0.31), int(ss*0.14), int(ss*0.69), int(ss*0.54)], fill=(248, 250, 252, 65))
    halo = halo.filter(ImageFilter.GaussianBlur(int(ss * 0.045)))
    canvas = Image.alpha_composite(canvas, halo)

    # 3. Körper im All & hervorgehobene Maske einsetzen
    canvas.paste(person_img, (0, 0), person_mask)

    # 4. Auf kreisrunden Siegelring beschneiden & Gold-/Karmesin-Fassung ziehen
    final_ring = Image.new("RGBA", (ss, ss), (0, 0, 0, 255))
    clip = Image.new("L", (ss, ss), 0)
    ImageDraw.Draw(clip).ellipse([int(ss*0.04), int(ss*0.04), int(ss*0.96), int(ss*0.96)], fill=255)
    final_ring.paste(canvas, (0, 0), clip)

    d = ImageDraw.Draw(final_ring)
    d.ellipse([ss*0.03, ss*0.03, ss*0.97, ss*0.97], outline=(235, 180, 40, 255), width=int(ss*0.024))
    d.ellipse([ss*0.065, ss*0.065, ss*0.935, ss*0.935], outline=(195, 32, 38, 225), width=int(ss*0.011))

    final_av = final_ring.resize((size, size), Image.Resampling.LANCZOS)
    final_av.save(OUT_AVATAR, "PNG")
    print(f"[SPACE AVATAR OK] Körper im All & Maske brillant hervorgehoben -> {OUT_AVATAR}")
    return OUT_AVATAR

def show_avatar_window():
    path = create_user_avatar_from_video(360)
    if not path or not os.path.exists(path):
        return
    root = tk.Tk()
    root.title("Gurkenick • Im All mit MIKA-Maske")
    root.configure(bg="#000000")
    root.attributes("-topmost", True)
    photo = ImageTk.PhotoImage(Image.open(path))
    lbl = tk.Label(root, image=photo, bg="#000000", bd=0)
    lbl.pack(padx=12, pady=12)
    root.bind("<Escape>", lambda e: root.destroy())
    root.mainloop()

if __name__ == "__main__":
    show_avatar_window()
