import glob, os
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

REPO_DIR = os.path.expanduser("~/mika_v2")
OUT_FACE = os.path.join(REPO_DIR, ".mika_face_static.png")
OUT_SEAL = os.path.join(REPO_DIR, ".mika_seal_render.png")

CANDIDATE_DIRS = [
    os.path.expanduser("~/Bilder/V"),
    os.path.expanduser("~/Pictures/V"),
    "/bilder/V",
    os.path.join(REPO_DIR, "private_mask"),
]

def find_perspective_photos():
    photos = []
    for d in CANDIDATE_DIRS:
        if os.path.isdir(d):
            for f in sorted(glob.glob(os.path.join(d, "*"))):
                if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                    photos.append(f)
    return photos

def isolate_on_black(im, box_size, contrast=1.32, brightness=0.92, alpha=255):
    im = ImageOps.exif_transpose(im).convert("RGBA")
    im = ImageOps.fit(im, (box_size, box_size), Image.Resampling.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(brightness)
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Sharpness(im).enhance(1.25)

    # Dunkle Hintergrund-Pixel weich auf reines Schwarz (0,0,0) ziehen, helle Maske bewahren
    gray = im.convert("L")
    lut = [0 if v < 58 else min(255, int((v - 58) * 1.35)) for v in range(256)]
    lum_mask = gray.point(lut).filter(ImageFilter.GaussianBlur(max(2, box_size // 90)))

    # Ovale Gesichts-Vignette für nahtlosen Übergang ins Schwarz
    oval = Image.new("L", (box_size, box_size), 0)
    ImageDraw.Draw(oval).ellipse(
        [int(box_size * 0.12), int(box_size * 0.06), int(box_size * 0.88), int(box_size * 0.94)],
        fill=255
    )
    oval = oval.filter(ImageFilter.GaussianBlur(max(6, box_size // 18)))

    combined_alpha = Image.composite(lum_mask, Image.new("L", (box_size, box_size), 0), oval)
    if alpha < 255:
        combined_alpha = combined_alpha.point(lambda p: int(p * (alpha / 255.0)))

    black_bg = Image.new("RGBA", (box_size, box_size), (0, 0, 0, 255))
    out = Image.composite(im, black_bg, combined_alpha)
    out.putalpha(combined_alpha)
    return out

def compose_perspective_seal(size=260):
    photos = find_perspective_photos()
    if not photos:
        print("[INFO] Keine Bilder unter ~/Bilder/V gefunden.")
        return None

    ss = size * 4
    canvas = Image.new("RGBA", (ss, ss), (0, 0, 0, 255))

    # 1. Seiten-Perspektiven als dezentes Relief auf tiefschwarzem Grund
    if len(photos) >= 2:
        side_sz = int(ss * 0.58)
        left_p = isolate_on_black(Image.open(photos[1]), side_sz, contrast=1.22, brightness=0.85, alpha=95)
        right_img = Image.open(photos[2]) if len(photos) >= 3 else ImageOps.mirror(Image.open(photos[1]))
        right_p = isolate_on_black(right_img, side_sz, contrast=1.22, brightness=0.85, alpha=95)

        canvas.alpha_composite(left_p, (int(ss * 0.04), int((ss - side_sz) // 2)))
        canvas.alpha_composite(right_p, (int(ss * 0.38), int((ss - side_sz) // 2)))

    # 2. Haupt-Perspektive brillant im Vordergrund auf reinem Schwarz
    main_sz = int(ss * 0.84)
    main_p = isolate_on_black(Image.open(photos[0]), main_sz, contrast=1.32, brightness=0.95, alpha=255)
    canvas.alpha_composite(main_p, ((ss - main_sz) // 2, (ss - main_sz) // 2))

    # 3. Gold- & Karmesin-Siegelring-Fassung auf reinem Schwarz (0,0,0)
    d = ImageDraw.Draw(canvas)
    d.ellipse([ss*0.03, ss*0.03, ss*0.97, ss*0.97], outline=(235, 180, 40, 255), width=int(ss*0.028))
    d.ellipse([ss*0.07, ss*0.07, ss*0.93, ss*0.93], outline=(195, 32, 38, 235), width=int(ss*0.013))

    out = canvas.resize((size, size), Image.Resampling.LANCZOS)
    out.save(OUT_FACE, "PNG")
    out.save(OUT_SEAL, "PNG")
    print(f"[BLACK BACKGROUND OK] {len(photos)} Perspektive(n) auf tiefschwarzem Hintergrund (#000000) vereint!")
    return OUT_FACE

if __name__ == "__main__":
    compose_perspective_seal(260)
