import math, os, sys
from PIL import Image, ImageDraw, ImageFilter

REPO_DIR = os.path.expanduser("~/mika_v2")
SVG_FILE = os.path.join(REPO_DIR, "mika_v_mask.svg")
PNG_FILE = os.path.join(REPO_DIR, ".mika_seal_render.png")

def bezier_points(p0, p1, p2, steps=40):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        x = (1 - t)**2 * p0[0] + 2 * (1 - t) * t * p1[0] + t**2 * p2[0]
        y = (1 - t)**2 * p0[1] + 2 * (1 - t) * t * p1[1] + t**2 * p2[1]
        pts.append((x, y))
    return pts

def render_v_mask_seal(size=256):
    ss = size * 4
    img = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = ss / 2.0

    # 1. Siegelring-Fassung (Onyx + Gold + Karmesin)
    d.ellipse([ss*0.03, ss*0.03, ss*0.97, ss*0.97], fill=(7, 10, 18, 255), outline=(245, 185, 35, 255), width=int(ss*0.030))
    d.ellipse([ss*0.072, ss*0.072, ss*0.928, ss*0.928], outline=(210, 32, 39, 240), width=int(ss*0.014))

    # 2. Großes Karmesin-V hinter der Maske
    d.line([(ss*0.18, ss*0.21), (c, ss*0.89), (ss*0.82, ss*0.21)], fill=(215, 30, 38, 245), width=int(ss*0.056), joint="curve")

    # 3. Plastische V-Masken-Kontur (weiche Bezier-Silhouetten)
    top_curve = bezier_points((ss*0.26, ss*0.29), (c, ss*0.14), (ss*0.74, ss*0.29), 40)
    right_cheek = bezier_points((ss*0.74, ss*0.29), (ss*0.76, ss*0.64), (c, ss*0.87), 40)
    left_cheek = bezier_points((c, ss*0.87), (ss*0.24, ss*0.64), (ss*0.26, ss*0.29), 40)
    face_poly = top_curve + right_cheek + left_cheek

    # Weicher Schatten unter der Maske
    shadow_layer = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow_layer)
    sd.polygon([(x, y + ss*0.015) for x, y in face_poly], fill=(0, 0, 0, 170))
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(ss*0.018))
    img = Image.alpha_composite(img, shadow_layer)
    d = ImageDraw.Draw(img)

    # Porzellan-Maske füllen + sanfte Wangenschatten
    d.polygon(face_poly, fill=(247, 241, 229, 255), outline=(135, 122, 106, 255))

    shade = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    shd = ImageDraw.Draw(shade)
    # Feine Schläfen- & Kiefer-Modellierung
    shd.ellipse([ss*0.26, ss*0.32, ss*0.36, ss*0.68], fill=(195, 180, 160, 75))
    shd.ellipse([ss*0.64, ss*0.32, ss*0.74, ss*0.68], fill=(195, 180, 160, 75))
    # Rosige Wangen-Akzente
    shd.ellipse([ss*0.31, ss*0.48, ss*0.41, ss*0.55], fill=(225, 45, 75, 85))
    shd.ellipse([ss*0.59, ss*0.48, ss*0.69, ss*0.55], fill=(225, 45, 75, 85))
    shade = shade.filter(ImageFilter.GaussianBlur(ss*0.016))

    # Maske auf Gesichtskontur clippen
    mask_alpha = Image.new("L", (ss, ss), 0)
    ImageDraw.Draw(mask_alpha).polygon(face_poly, fill=255)
    img.paste(Image.alpha_composite(img, shade), (0, 0), mask_alpha)
    d = ImageDraw.Draw(img)

    # 4. Geschwungene Brauen (typischer hoher Bogen)
    brow_l = bezier_points((ss*0.31, ss*0.37), (ss*0.39, ss*0.29), (ss*0.46, ss*0.36), 30)
    brow_r = bezier_points((ss*0.54, ss*0.36), (ss*0.61, ss*0.29), (ss*0.69, ss*0.37), 30)
    d.line(brow_l, fill=(22, 20, 18, 255), width=int(ss*0.022), joint="curve")
    d.line(brow_r, fill=(22, 20, 18, 255), width=int(ss*0.022), joint="curve")

    # 5. Schmale, lächelnde Augen
    eye_l = bezier_points((ss*0.33, ss*0.42), (ss*0.39, ss*0.37), (ss*0.45, ss*0.42), 25) + bezier_points((ss*0.45, ss*0.42), (ss*0.39, ss*0.44), (ss*0.33, ss*0.42), 25)
    eye_r = bezier_points((ss*0.55, ss*0.42), (ss*0.61, ss*0.37), (ss*0.67, ss*0.42), 25) + bezier_points((ss*0.67, ss*0.42), (ss*0.61, ss*0.44), (ss*0.55, ss*0.42), 25)
    d.polygon(eye_l, fill=(20, 18, 16, 255))
    d.polygon(eye_r, fill=(20, 18, 16, 255))

    # 6. Gezwirbelter Schnurrbart (nach oben geschwungene Spitzen)
    stache_l = bezier_points((c, ss*0.57), (ss*0.39, ss*0.53), (ss*0.31, ss*0.57), 30)
    stache_r = bezier_points((c, ss*0.57), (ss*0.61, ss*0.53), (ss*0.69, ss*0.57), 30)
    d.line(stache_l, fill=(22, 20, 18, 255), width=int(ss*0.024), joint="curve")
    d.line(stache_r, fill=(22, 20, 18, 255), width=int(ss*0.024), joint="curve")

    # 7. Feines Lächeln & spitzer Kinnbart
    smile = bezier_points((ss*0.36, ss*0.61), (c, ss*0.68), (ss*0.64, ss*0.61), 30)
    d.line(smile, fill=(22, 20, 18, 255), width=int(ss*0.017), joint="curve")
    d.polygon([(ss*0.47, ss*0.66), (ss*0.53, ss*0.66), (c, ss*0.81)], fill=(22, 20, 18, 255))

    final_img = img.resize((size, size), Image.Resampling.LANCZOS)
    final_img.save(PNG_FILE, "PNG")
    return PNG_FILE

def render_terminal_truecolor_graphic(width=46):
    path = render_v_mask_seal(256)
    im = Image.open(path).convert("RGBA").resize((width, width), Image.Resampling.LANCZOS)
    px = im.load()

    lines = []
    for y in range(0, width - 1, 2):
        row = ["      "]
        for x in range(width):
            r1, g1, b1, a1 = px[x, y]
            r2, g2, b2, a2 = px[x, y + 1]
            if a1 < 40 and a2 < 40:
                row.append("\033[0m ")
            elif a1 < 40:
                row.append(f"\033[0m\033[38;2;{r2};{g2};{b2}m▄")
            elif a2 < 40:
                row.append(f"\033[0m\033[38;2;{r1};{g1};{b1}m▀")
            else:
                row.append(f"\033[38;2;{r1};{g1};{b1}m\033[48;2;{r2};{g2};{b2}m▀")
        row.append("\033[0m")
        lines.append("".join(row))
    print("\n".join(lines))

def open_gui_seal_window():
    import tkinter as tk
    from PIL import ImageTk
    path = render_v_mask_seal(260)
    root = tk.Tk()
    root.title("MIKA V-Siegel")
    root.configure(bg="#020408")
    root.attributes("-topmost", True)
    photo = ImageTk.PhotoImage(Image.open(path))
    lbl = tk.Label(root, image=photo, bg="#020408", bd=0)
    lbl.pack(padx=14, pady=14)
    root.bind("<Escape>", lambda e: root.destroy())
    root.mainloop()

if __name__ == "__main__":
    if "--window" in sys.argv:
        open_gui_seal_window()
    else:
        render_terminal_truecolor_graphic(46)
