import glob, os, shutil, subprocess, tempfile
import tkinter as tk
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps, ImageTk

REPO_DIR = os.path.expanduser("~/mika_v2")
PRIV_DIR = os.path.join(REPO_DIR, "private_mask")
OUT_AVATAR = os.path.join(PRIV_DIR, "mika_user_avatar.png")

VIDEO_EXTS = (".mp4", ".mkv", ".mov", ".webm", ".avi", ".m4v")
IMAGE_EXTS = (".jpg", ".jpeg", ".png", ".webp")

SEARCH_DIRS = [
    os.path.expanduser("~/Bilder/V"),
    os.path.expanduser("~/Pictures/V"),
    "/bilder/V",
]

def find_media_in_v():
    videos, ref_images = [], []
    for d in SEARCH_DIRS:
        if os.path.isdir(d):
            for f in sorted(glob.glob(os.path.join(d, "*")), key=os.path.getmtime, reverse=True):
                low = f.lower()
                if low.endswith(VIDEO_EXTS):
                    videos.append(f)
                elif low.endswith(IMAGE_EXTS):
                    ref_images.append(f)
    return videos, ref_images

def extract_best_flashfree_frame(video_path):
    if not shutil.which("ffmpeg"):
        print("[FEHLER] ffmpeg wird für die Video-Frame-Analyse benötigt.")
        return None

    tmp_dir = tempfile.mkdtemp(prefix="mika_vid_")
    pattern = os.path.join(tmp_dir, "frame_%03d.png")
    # Zieht 12 gleichmäßige Frames aus dem Video
    subprocess.run(
        ["ffmpeg", "-loglevel", "quiet", "-i", video_path, "-vf", "fps=2,scale=960:-1", "-vframes", "12", pattern],
        check=False
    )
    frames = sorted(glob.glob(os.path.join(tmp_dir, "frame_*.png")))
    if not frames:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        return None

    # Wähle den blitzfreien Frame mit der besten ausgewogenen Planetarium- & Gesichtsschärfe (keine Überbelichtung)
    best_frame = None
    best_score = -1.0
    for fp in frames:
        im = Image.open(fp).convert("L")
        hist = im.histogram()
        total_px = sum(hist)
        # Prüfe auf Blitz-Überbelichtung (Pixel > 245)
        blown_out = sum(hist[245:]) / max(1, total_px)
        if blown_out > 0.12:
            continue  # Blitz-Frame überspringen!
        # Schärfe- & Detail-Score (Edge-Filter)
        edges = im.filter(ImageFilter.FIND_EDGES)
        edge_energy = sum(edges.histogram()[40:]) / max(1, total_px)
        if edge_energy > best_score:
            best_score = edge_energy
            best_frame = im_color = Image.open(fp).convert("RGBA")

    if best_frame is None:
        best_frame = Image.open(frames[len(frames)//2]).convert("RGBA")

    shutil.rmtree(tmp_dir, ignore_errors=True)
    return best_frame

def create_user_avatar_from_video(size=340):
    os.makedirs(PRIV_DIR, exist_ok=True)
    videos, ref_images = find_media_in_v()

    print("=== 🌌 MIKA VIDEO- & PLANETARIUMS-AVATAR-STUDIO (100% LOKAL) ===")
    print(f"  Referenz-Bilder (nur Stil-Orientierung) : {len(ref_images)} Datei(en)")
    print(f"  Gefundene Videos (ohne Blitz)           : {len(videos)} Datei(en)")

    if not videos:
        print("[INFO] Bitte lege ein kurzes Video (ohne Blitz, mit Homeplanetarium-Milchstraße) in ~/Bilder/V ab.")
        return None

    vid_path = videos[0]
    frame = extract_best_flashfree_frame(vid_path)
    if frame is None:
        return None

    # Referenz-Helligkeit aus den Bildern als ruhigen Zielwert ableiten
    ref_contrast = 1.18
    if ref_images:
        try:
            ref_im = ImageOps.exif_transpose(Image.open(ref_images[0])).convert("L")
            mean_l = sum(i * c for i, c in enumerate(ref_im.histogram())) / max(1, sum(ref_im.histogram()))
            ref_contrast = 1.24 if mean_l < 90 else 1.14
        except Exception:
            pass

    ss = size * 3
    # 1. Quadratischen Bildausschnitt mit Person (Gurkenick-Shirt) & Milchstraßen-Hintergrund zentrieren
    av = ImageOps.fit(frame, (ss, ss), Image.Resampling.LANCZOS, centering=(0.5, 0.45))

    # 2. Milchstraßen-Projektion im Hintergrund & Gurkenick-Farben sanft herausarbeiten
    av = ImageEnhance.Contrast(av).enhance(ref_contrast)
    av = ImageEnhance.Color(av).enhance(1.22)
    av = ImageEnhance.Sharpness(av).enhance(1.20)

    # 3. Tiefschwarzer Siegelring-Rahmen (#000000) mit Gold- & Milchstraßen-Cyan-Linie
    canvas = Image.new("RGBA", (ss, ss), (0, 0, 0, 255))
    clip = Image.new("L", (ss, ss), 0)
    ImageDraw.Draw(clip).ellipse([int(ss*0.04), int(ss*0.04), int(ss*0.96), int(ss*0.96)], fill=255)
    canvas.paste(av, (0, 0), clip)

    d = ImageDraw.Draw(canvas)
    d.ellipse([ss*0.03, ss*0.03, ss*0.97, ss*0.97], outline=(235, 180, 40, 255), width=int(ss*0.024))
    d.ellipse([ss*0.065, ss*0.065, ss*0.935, ss*0.935], outline=(56, 189, 248, 210), width=int(ss*0.011))

    final_av = canvas.resize((size, size), Image.Resampling.LANCZOS)
    final_av.save(OUT_AVATAR, "PNG")
    print(f"[AVATAR OK] Dein Avatar aus '{os.path.basename(vid_path)}' (mit Milchstraßen-Hintergrund & Gurkenick-Motiv) wurde privat unter {OUT_AVATAR} erstellt!")
    return OUT_AVATAR

def show_avatar_window():
    path = create_user_avatar_from_video(340)
    if not path or not os.path.exists(path):
        return
    root = tk.Tk()
    root.title("Gurkenick Avatar • Milchstraßen-Siegel")
    root.configure(bg="#000000")
    root.attributes("-topmost", True)
    photo = ImageTk.PhotoImage(Image.open(path))
    lbl = tk.Label(root, image=photo, bg="#000000", bd=0)
    lbl.pack(padx=12, pady=12)
    root.bind("<Escape>", lambda e: root.destroy())
    root.mainloop()

if __name__ == "__main__":
    show_avatar_window()
