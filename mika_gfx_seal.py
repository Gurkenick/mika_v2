import math, os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter

REPO_DIR = os.path.expanduser("~/mika_v2")
SVG_FILE = os.path.join(REPO_DIR, "mika_v_mask.svg")
PNG_FILE = os.path.join(REPO_DIR, ".mika_seal_render.png")

def render_highres_seal(size=256):
    # 1. Bevorzuge rsvg-convert oder inkscape für echte Vektor-Kantenglättung
    if os.path.exists(SVG_FILE) and shutil.which("rsvg-convert"):
        subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), SVG_FILE, "-o", PNG_FILE], check=False)
        if os.path.exists(PNG_FILE):
            return PNG_FILE

    # 2. Natives 4x-Supersampling-Grafik-Rendering über Pillow (garantiert verfügbar)
    ss = size * 4
    img = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = ss // 2

    # Äußerer Gold- & Karmesin-Siegelring
    d.ellipse([int(ss*0.03), int(ss*0.03), int(ss*0.97), int(ss*0.97)], fill=(8, 12, 22, 255), outline=(251, 191, 36, 255), width=int(ss*0.032))
    d.ellipse([int(ss*0.075), int(ss*0.075), int(ss*0.925), int(ss*0.925)], outline=(220, 38, 38, 230), width=int(ss*0.014))

    # Leuchtendes rotes V im Hintergrund
    v_pts = [(int(ss*0.18), int(ss*0.20)), (c, int(ss*0.88)), (int(ss*0.82), int(ss*0.20))]
    d.line(v_pts, fill=(220, 38, 38, 235), width=int(ss*0.052), joint="curve")

    # Brillante Porzellan-Maske im Vordergrund (Elfenbein-Ton)
    mask_poly = [
        (int(ss*0.27), int(ss*0.26)), (c, int(ss*0.17)), (int(ss*0.73), int(ss*0.26)),
        (int(ss*0.69), int(ss*0.60)), (c, int(ss*0.85)), (int(ss*0.31), int(ss*0.60))
    ]
    d.polygon(mask_poly, fill=(248, 243, 232, 255), outline=(140, 130, 115, 255))

    # Wangen-Patina
    d.ellipse([int(ss*0.31), int(ss*0.47), int(ss*0.40), int(ss*0.53)], fill=(225, 29, 72, 75))
    d.ellipse([int(ss*0.60), int(ss*0.47), int(ss*0.69), int(ss*0.53)], fill=(225, 29, 72, 75))

    # Geschwungene Brauen & wache Augen
    d.arc([int(ss*0.32), int(ss*0.31), int(ss*0.47), int(ss*0.41)], start=195, end=345, fill=(28, 25, 23, 255), width=int(ss*0.022))
    d.arc([int(ss*0.53), int(ss*0.31), int(ss*0.68), int(ss*0.41)], start=195, end=345, fill=(28, 25, 23, 255), width=int(ss*0.022))
    d.ellipse([int(ss*0.34), int(ss*0.39), int(ss*0.45), int(ss*0.44)], fill=(28, 25, 23, 255))
    d.ellipse([int(ss*0.55), int(ss*0.39), int(ss*0.66), int(ss*0.44)], fill=(28, 25, 23, 255))

    # Klassischer Schnurrbart, Lächeln & Spitzbart
    d.line([(int(ss*0.33), int(ss*0.56)), (c, int(ss*0.53)), (int(ss*0.67), int(ss*0.56))], fill=(28, 25, 23, 255), width=int(ss*0.022))
    d.arc([int(ss*0.37), int(ss*0.54), int(ss*0.63), int(ss*0.67)], start=15, end=165, fill=(28, 25, 23, 255), width=int(ss*0.016))
    d.polygon([(int(ss*0.47), int(ss*0.64)), (int(ss*0.53), int(ss*0.64)), (c, int(ss*0.78))], fill=(28, 25, 23, 255))

    final_img = img.resize((size, size), Image.Resampling.LANCZOS)
    final_img.save(PNG_FILE, "PNG")
    return PNG_FILE

def render_terminal_truecolor_graphic(width=44):
    path = render_highres_seal(256)
    im = Image.open(path).convert("RGBA")
    h = width
    im = im.resize((width, h), Image.Resampling.LANCZOS)
    px = im.load()

    lines = []
    for y in range(0, h - 1, 2):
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
    path = render_highres_seal(240)
    root = tk.Tk()
    root.title("MIKA Siegelring")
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
        render_terminal_truecolor_graphic(44)
