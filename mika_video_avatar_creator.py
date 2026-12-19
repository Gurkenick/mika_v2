import glob, os, shutil, subprocess, tempfile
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

def isolate_subject_on_pure_black(im_rgba):
    w, h = im_rgba.size
    hsv = im_rgba.convert("RGB").convert("HSV")
    px_hsv = hsv.load()

    # 1. Weiches Fokus-Oval für Kopf & Gurkenick-Shirt; alles außen verschmilzt ins reine Schwarz
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).ellipse(
        [int(w * 0.22), int(h * 0.16), int(w * 0.78), int(h * 0.92)],
        fill=255
    )
    # Randbereiche mit heller Wand oder schwachen Hintergrund-Sternen zusätzlich abdunkeln
    m_px = mask.load()
    cx, cy = w * 0.50, h * 0.55
    rx, ry = w * 0.24, h * 0.34

    for y in range(h):
        dy = (y - cy) / ry
        for x in range(w):
            if m_px[x, y] == 0:
                continue
            dx = (x - cx) / rx
            dist2 = dx * dx + dy * dy
            if dist2 > 0.85:
                _, sat, val = px_hsv[x, y]
                # Helle Wand (sat < 45) oder dunkle Sterne (val < 95) am Rand komplett ins Schwarz ziehen
                if sat < 45 or val < 95:
                    m_px[x, y] = 0

    soft_mask = mask.filter(ImageFilter.GaussianBlur(max(10, w // 32)))
    black_bg = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    return Image.composite(im_rgba, black_bg, soft_mask)

def create_user_avatar_from_video(size=340):
    os.makedirs(PRIV_DIR, exist_ok=True)
    vid_path = find_video_in_v()
    if not vid_path:
        print("[INFO] Kein Video unter ~/Bilder/V gefunden.")
        return None

    frame = extract_best_flashfree_frame(vid_path)
    if frame is None:
        return None

    ss = size * 3
    av = ImageOps.fit(frame, (ss, ss), Image.Resampling.LANCZOS, centering=(0.5, 0.48))
    av = isolate_subject_on_pure_black(av)

    av = ImageEnhance.Contrast(av).enhance(1.18)
    av = ImageEnhance.Color(av).enhance(1.20)
    av = ImageEnhance.Sharpness(av).enhance(1.18)

    canvas = Image.new("RGBA", (ss, ss), (0, 0, 0, 255))
    clip = Image.new("L", (ss, ss), 0)
    ImageDraw.Draw(clip).ellipse([int(ss*0.04), int(ss*0.04), int(ss*0.96), int(ss*0.96)], fill=255)
    canvas.paste(av, (0, 0), clip)

    d = ImageDraw.Draw(canvas)
    d.ellipse([ss*0.03, ss*0.03, ss*0.97, ss*0.97], outline=(235, 180, 40, 255), width=int(ss*0.024))
    d.ellipse([ss*0.065, ss*0.065, ss*0.935, ss*0.935], outline=(56, 189, 248, 200), width=int(ss*0.011))

    final_av = canvas.resize((size, size), Image.Resampling.LANCZOS)
    final_av.save(OUT_AVATAR, "PNG")
    print(f"[PURE BLACK MERGE OK] Hintergrund inklusive Sterne komplett mit #000000 verschmolzen -> {OUT_AVATAR}")
    return OUT_AVATAR

def show_avatar_window():
    path = create_user_avatar_from_video(340)
    if not path or not os.path.exists(path):
        return
    root = tk.Tk()
    root.title("Gurkenick Avatar • Tiefschwarz (#000000)")
    root.configure(bg="#000000")
    root.attributes("-topmost", True)
    photo = ImageTk.PhotoImage(Image.open(path))
    lbl = tk.Label(root, image=photo, bg="#000000", bd=0)
    lbl.pack(padx=12, pady=12)
    root.bind("<Escape>", lambda e: root.destroy())
    root.mainloop()

if __name__ == "__main__":
    show_avatar_window()
