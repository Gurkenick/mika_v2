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

def compose_perspective_seal(size=260):
    photos = find_perspective_photos()
    if not photos:
        print("[INFO] Keine Bilder unter ~/Bilder/V gefunden. Bitte Ordnerpfad prüfen.")
        return None

    ss = size * 4
    c = ss // 2
    canvas = Image.new("RGBA", (ss, ss), (4, 7, 14, 255))

    def prep_face(path, box_size, contrast=1.18, alpha=255):
        im = ImageOps.exif_transpose(Image.open(path)).convert("RGBA")
        im = ImageOps.fit(im, (box_size, box_size), Image.Resampling.LANCZOS)
        im = ImageEnhance.Contrast(im).enhance(contrast)
        im = ImageEnhance.Sharpness(im).enhance(1.22)
        if alpha < 255:
            r, g, b, a = im.split()
            a = a.point(lambda p: int(p * (alpha / 255.0)))
            im = Image.merge("RGBA", (r, g, b, a))
        return im

    # 1. Wenn mehrere Perspektiven vorhanden sind: Seiten-Perspektiven als sanftes Relief links & rechts
    if len(photos) >= 2:
        side_sz = int(ss * 0.56)
        left_p = prep_face(photos[1], side_sz, contrast=1.10, alpha=88)
        right_src = photos[2] if len(photos) >= 3 else ImageOps.mirror(Image.open(photos[1]))
        if isinstance(right_src, str):
            right_p = prep_face(right_src, side_sz, contrast=1.10, alpha=88)
        else:
            right_p = ImageOps.fit(ImageOps.exif_transpose(right_src).convert("RGBA"), (side_sz, side_sz), Image.Resampling.LANCZOS)
            r, g, b, a = right_p.split()
            right_p = Image.merge("RGBA", (r, g, b, a.point(lambda p: int(p * 0.34))))

        canvas.alpha_composite(left_p, (int(ss * 0.06), int((ss - side_sz) // 2)))
        canvas.alpha_composite(right_p, (int(ss * 0.38), int((ss - side_sz) // 2)))

    # 2. Haupt-Perspektive zentriert & brillant im Vordergrund
    main_sz = int(ss * 0.82)
    main_p = prep_face(photos[0], main_sz, contrast=1.20, alpha=255)
    soft_mask = Image.new("L", (main_sz, main_sz), 0)
    ImageDraw.Draw(soft_mask).ellipse([int(main_sz*0.03), int(main_sz*0.03), int(main_sz*0.97), int(main_sz*0.97)], fill=255)
    soft_mask = soft_mask.filter(ImageFilter.GaussianBlur(int(ss * 0.012)))
    canvas.paste(main_p, ((ss - main_sz) // 2, (ss - main_sz) // 2), soft_mask)

    # 3. Auf kreisrunden Siegelring zuschneiden
    ring_clip = Image.new("L", (ss, ss), 0)
    ImageDraw.Draw(ring_clip).ellipse([int(ss*0.04), int(ss*0.04), int(ss*0.96), int(ss*0.96)], fill=255)
    final_canvas = Image.new("RGBA", (ss, ss), (2, 4, 8, 255))
    final_canvas.paste(canvas, (0, 0), ring_clip)

    # 4. Gold- & Karmesin-Siegelring-Fassung darüberlegen
    d = ImageDraw.Draw(final_canvas)
    d.ellipse([ss*0.03, ss*0.03, ss*0.97, ss*0.97], outline=(235, 180, 40, 255), width=int(ss*0.028))
    d.ellipse([ss*0.07, ss*0.07, ss*0.93, ss*0.93], outline=(195, 32, 38, 235), width=int(ss*0.013))

    out = final_canvas.resize((size, size), Image.Resampling.LANCZOS)
    out.save(OUT_FACE, "PNG")
    out.save(OUT_SEAL, "PNG")
    print(f"[PERSPECTIVE FUSION OK] {len(photos)} Perspektive(n) aus '{os.path.dirname(photos[0])}' zu statischem MIKA-Siegel vereint!")
    return OUT_FACE

if __name__ == "__main__":
    compose_perspective_seal(260)
