import math, os, time
import tkinter as tk
from PIL import Image, ImageDraw, ImageFilter, ImageTk

REPO_DIR = os.path.expanduser("~/mika_v2")
PNG_FACE = os.path.join(REPO_DIR, ".mika_face_live.png")

def bezier(p0, p1, p2, steps=36):
    return [
        (
            (1 - t)**2 * p0[0] + 2 * (1 - t) * t * p1[0] + t**2 * p2[0],
            (1 - t)**2 * p0[1] + 2 * (1 - t) * t * p1[1] + t**2 * p2[1]
        )
        for i in range(steps + 1) for t in [i / steps]
    ]

def draw_mika_face_frame(size=220, blink=0.0, voice_glow=0.0):
    ss = size * 3
    img = Image.new("RGBA", (ss, ss), (2, 4, 8, 255))
    d = ImageDraw.Draw(img)
    c = ss / 2.0

    # 1. Äußerer Siegel- & Aura-Ring (pulsiert mit Stimme)
    glow_r = int(200 + 55 * voice_glow)
    d.ellipse([ss*0.03, ss*0.03, ss*0.97, ss*0.97], fill=(8, 12, 22, 255), outline=(245, 185, 35, 255), width=int(ss*0.028))
    d.ellipse([ss*0.07, ss*0.07, ss*0.93, ss*0.93], outline=(glow_r, 32, 45, 235), width=int(ss*(0.014 + 0.008*voice_glow)))

    # 2. Leuchtendes V im Hintergrund
    d.line([(ss*0.18, ss*0.21), (c, ss*0.89), (ss*0.82, ss*0.21)], fill=(glow_r, 30, 42, 240), width=int(ss*0.054), joint="curve")

    # 3. Plastische Porzellan-Maske als MIKAs Gesicht
    face_poly = (
        bezier((ss*0.26, ss*0.29), (c, ss*0.14), (ss*0.74, ss*0.29), 36) +
        bezier((ss*0.74, ss*0.29), (ss*0.76, ss*0.64), (c, ss*0.87), 36) +
        bezier((c, ss*0.87), (ss*0.24, ss*0.64), (ss*0.26, ss*0.29), 36)
    )
    d.polygon(face_poly, fill=(247, 241, 229, 255), outline=(135, 122, 106, 255))

    # Sanfte Wangen-Patina
    shade = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    shd = ImageDraw.Draw(shade)
    shd.ellipse([ss*0.31, ss*0.48, ss*0.41, ss*0.55], fill=(225, 45, 75, int(80 + 35*voice_glow)))
    shd.ellipse([ss*0.59, ss*0.48, ss*0.69, ss*0.55], fill=(225, 45, 75, int(80 + 35*voice_glow)))
    shade = shade.filter(ImageFilter.GaussianBlur(ss*0.015))
    mask_alpha = Image.new("L", (ss, ss), 0)
    ImageDraw.Draw(mask_alpha).polygon(face_poly, fill=255)
    img.paste(Image.alpha_composite(img, shade), (0, 0), mask_alpha)
    d = ImageDraw.Draw(img)

    # 4. Geschwungene Brauen
    d.line(bezier((ss*0.31, ss*0.37), (ss*0.39, ss*0.29), (ss*0.46, ss*0.36), 25), fill=(22, 20, 18, 255), width=int(ss*0.022), joint="curve")
    d.line(bezier((ss*0.54, ss*0.36), (ss*0.61, ss*0.29), (ss*0.69, ss*0.37), 25), fill=(22, 20, 18, 255), width=int(ss*0.022), joint="curve")

    # 5. Lebendige Augen (mit natürlichem Blinzeln)
    eye_open = max(0.08, 1.0 - blink)
    top_y = 0.42 - 0.048 * eye_open
    bot_y = 0.42 + 0.022 * eye_open
    eye_l = bezier((ss*0.33, ss*0.42), (ss*0.39, ss*top_y), (ss*0.45, ss*0.42), 20) + bezier((ss*0.45, ss*0.42), (ss*0.39, ss*bot_y), (ss*0.33, ss*0.42), 20)
    eye_r = bezier((ss*0.55, ss*0.42), (ss*0.61, ss*top_y), (ss*0.67, ss*0.42), 20) + bezier((ss*0.67, ss*0.42), (ss*0.61, ss*bot_y), (ss*0.55, ss*0.42), 20)
    d.polygon(eye_l, fill=(20, 18, 16, 255))
    d.polygon(eye_r, fill=(20, 18, 16, 255))

    # 6. Gezwirbelter Schnurrbart, Lächeln & Spitzbart
    d.line(bezier((c, ss*0.57), (ss*0.39, ss*0.53), (ss*0.31, ss*0.57), 25), fill=(22, 20, 18, 255), width=int(ss*0.024), joint="curve")
    d.line(bezier((c, ss*0.57), (ss*0.61, ss*0.53), (ss*0.69, ss*0.57), 25), fill=(22, 20, 18, 255), width=int(ss*0.024), joint="curve")
    smile_y = 0.68 + 0.025 * voice_glow
    d.line(bezier((ss*0.36, ss*0.61), (c, ss*smile_y), (ss*0.64, ss*0.61), 25), fill=(22, 20, 18, 255), width=int(ss*0.017), joint="curve")
    d.polygon([(ss*0.47, ss*0.66), (ss*0.53, ss*0.66), (c, ss*0.81)], fill=(22, 20, 18, 255))

    out = img.resize((size, size), Image.Resampling.LANCZOS)
    out.save(PNG_FACE, "PNG")
    return out

def launch_mika_face_window():
    root = tk.Tk()
    root.title("MIKA")
    root.configure(bg="#020408")
    root.attributes("-topmost", True)
    lbl = tk.Label(root, bg="#020408", bd=0)
    lbl.pack(padx=10, pady=10)
    root.bind("<Escape>", lambda e: root.destroy())

    t0 = time.monotonic()
    def tick():
        dt = time.monotonic() - t0
        # Sanftes Blinzeln alle ~4.2 Sekunden
        cycle = dt % 4.2
        blink = math.sin((cycle / 0.22) * math.pi) if cycle < 0.22 else 0.0
        glow = 0.5 + 0.5 * math.sin(dt * 2.2)
        im = draw_mika_face_frame(210, blink=blink, voice_glow=glow)
        tk_img = ImageTk.PhotoImage(im)
        lbl.configure(image=tk_img)
        lbl.image = tk_img
        root.after(70, tick)

    tick()
    root.mainloop()

if __name__ == "__main__":
    launch_mika_face_window()
