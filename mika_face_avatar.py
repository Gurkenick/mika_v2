from mika_mask_perspective_fusion import compose_perspective_seal
import os
import tkinter as tk
from PIL import Image, ImageDraw, ImageFilter, ImageTk

REPO_DIR = os.path.expanduser("~/mika_v2")
PNG_FACE = os.path.join(REPO_DIR, ".mika_face_static.png")

def bezier(p0, p1, p2, steps=40):
    return [
        (
            (1 - t)**2 * p0[0] + 2 * (1 - t) * t * p1[0] + t**2 * p2[0],
            (1 - t)**2 * p0[1] + 2 * (1 - t) * t * p1[1] + t**2 * p2[1]
        )
        for i in range(steps + 1) for t in [i / steps]
    ]

def render_static_emotionless_face(size=240):
    ss = size * 4
    img = Image.new("RGBA", (ss, ss), (2, 4, 8, 255))
    d = ImageDraw.Draw(img)
    c = ss / 2.0

    # 1. Statischer Gold- und Onyx-Siegelring
    d.ellipse([ss*0.03, ss*0.03, ss*0.97, ss*0.97], fill=(7, 10, 18, 255), outline=(235, 180, 40, 255), width=int(ss*0.028))
    d.ellipse([ss*0.072, ss*0.072, ss*0.928, ss*0.928], outline=(195, 32, 38, 235), width=int(ss*0.014))

    # 2. Statisches Karmesin-V im Hintergrund
    d.line([(ss*0.18, ss*0.21), (c, ss*0.89), (ss*0.82, ss*0.21)], fill=(195, 32, 38, 235), width=int(ss*0.052), joint="curve")

    # 3. Unbewegte, klassische Porzellan-Maske (emotionslos & ruhig)
    face_poly = (
        bezier((ss*0.26, ss*0.29), (c, ss*0.14), (ss*0.74, ss*0.29), 40) +
        bezier((ss*0.74, ss*0.29), (ss*0.76, ss*0.64), (c, ss*0.87), 40) +
        bezier((c, ss*0.87), (ss*0.24, ss*0.64), (ss*0.26, ss*0.29), 40)
    )
    d.polygon(face_poly, fill=(246, 240, 228, 255), outline=(130, 118, 104, 255))

    # Dezente klassische Porzellan-Schattierung
    shade = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    shd = ImageDraw.Draw(shade)
    shd.ellipse([ss*0.26, ss*0.32, ss*0.36, ss*0.68], fill=(190, 176, 156, 70))
    shd.ellipse([ss*0.64, ss*0.32, ss*0.74, ss*0.68], fill=(190, 176, 156, 70))
    shade = shade.filter(ImageFilter.GaussianBlur(ss*0.016))
    mask_alpha = Image.new("L", (ss, ss), 0)
    ImageDraw.Draw(mask_alpha).polygon(face_poly, fill=255)
    img.paste(Image.alpha_composite(img, shade), (0, 0), mask_alpha)
    d = ImageDraw.Draw(img)

    # 4. Ruhige, symmetrische Brauen
    d.line(bezier((ss*0.31, ss*0.37), (ss*0.39, ss*0.30), (ss*0.46, ss*0.36), 30), fill=(22, 20, 18, 255), width=int(ss*0.021), joint="curve")
    d.line(bezier((ss*0.54, ss*0.36), (ss*0.61, ss*0.30), (ss*0.69, ss*0.37), 30), fill=(22, 20, 18, 255), width=int(ss*0.021), joint="curve")

    # 5. Unbewegte, neutrale Augen (kein Blinzeln)
    eye_l = bezier((ss*0.33, ss*0.42), (ss*0.39, ss*0.38), (ss*0.45, ss*0.42), 25) + bezier((ss*0.45, ss*0.42), (ss*0.39, ss*0.44), (ss*0.33, ss*0.42), 25)
    eye_r = bezier((ss*0.55, ss*0.42), (ss*0.61, ss*0.38), (ss*0.67, ss*0.42), 25) + bezier((ss*0.67, ss*0.42), (ss*0.61, ss*0.44), (ss*0.55, ss*0.42), 25)
    d.polygon(eye_l, fill=(20, 18, 16, 255))
    d.polygon(eye_r, fill=(20, 18, 16, 255))

    # 6. Klassischer Bart & stille, neutrale Mundlinie
    d.line(bezier((c, ss*0.57), (ss*0.39, ss*0.53), (ss*0.31, ss*0.57), 30), fill=(22, 20, 18, 255), width=int(ss*0.023), joint="curve")
    d.line(bezier((c, ss*0.57), (ss*0.61, ss*0.53), (ss*0.69, ss*0.57), 30), fill=(22, 20, 18, 255), width=int(ss*0.023), joint="curve")
    d.line(bezier((ss*0.37, ss*0.62), (c, ss*0.66), (ss*0.63, ss*0.62), 30), fill=(22, 20, 18, 255), width=int(ss*0.016), joint="curve")
    d.polygon([(ss*0.47, ss*0.66), (ss*0.53, ss*0.66), (c, ss*0.81)], fill=(22, 20, 18, 255))

    out = img.resize((size, size), Image.Resampling.LANCZOS)
    out.save(PNG_FACE, "PNG")
    return PNG_FACE

def show_static_face_window():
    path = compose_perspective_seal(260) or render_static_emotionless_face(240)
    root = tk.Tk()
    root.title("MIKA")
    root.configure(bg="#020408")
    root.attributes("-topmost", True)
    photo = ImageTk.PhotoImage(Image.open(path))
    lbl = tk.Label(root, image=photo, bg="#020408", bd=0)
    lbl.pack(padx=12, pady=12)
    root.bind("<Escape>", lambda e: root.destroy())
    root.mainloop()

if __name__ == "__main__":
    show_static_face_window()
