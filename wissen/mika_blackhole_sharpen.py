import sys, os
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance

if len(sys.argv) < 2:
    print("Nutzung: python3 ~/mika_v2/mika_blackhole_sharpen.py <pfad_zum_bild>")
    sys.exit(1)

src_path = os.path.expanduser(sys.argv[1])
out_path = os.path.expanduser("~/mika_v2/mika_blackhole_4k_sharp.png")

im = Image.open(src_path).convert("RGB")
# Auf hochaufloesende Smartphone-Breite (min. 1440px) skalieren, Seitenverhaeltnis erhalten
target_w = max(1440, im.width)
target_h = int(im.height * (target_w / im.width))
im_up = im.resize((target_w, target_h), Image.LANCZOS)

# In YCbCr zerlegen: Nur Helligkeit (Y) mehrstufig schaerfen, Farben (Cb/Cr) sanft glaetten (0 Farbrauschen!)
ycbcr = im_up.convert("YCbCr")
y, cb, cr = ycbcr.split()

# Stufe 1: Feinstruktur-Deconvolution auf Akkretionsscheibe & Galaxienarme
y_sharp = y.filter(ImageFilter.UnsharpMask(radius=1.6, percent=175, threshold=2))
# Stufe 2: Mikro-Kanten-Schaerfe auf Sternen & Photon-Ring
y_sharp = y_sharp.filter(ImageFilter.UnsharpMask(radius=0.6, percent=115, threshold=1))

# Schwarzes-Loch-Zentrum tiefschwarz halten & hellen Ring brillant abheben
y_arr = np.array(y_sharp, dtype=np.float32) / 255.0
# S-Kurve mit tiefem Schwarzwert-Anker
y_arr = np.clip(((y_arr - 0.03) / 0.97), 0.0, 1.0) ** 1.08
y_final = Image.fromarray((y_arr * 255.0).astype(np.uint8), "L")

cb_clean = cb.filter(ImageFilter.GaussianBlur(0.8))
cr_clean = cr.filter(ImageFilter.GaussianBlur(0.8))

res = Image.merge("YCbCr", (y_final, cb_clean, cr_clean)).convert("RGB")
res = ImageEnhance.Color(res).enhance(1.12)
res.save(out_path, optimize=True)
print(f"[OK] Gestochen scharf gespeichert: {out_path} ({res.size[0]}x{res.size[1]} px)")

EVENT_HORIZON_PHYSICS = [
    ("1. Zeitdehnung (Außen vs. Innen)", "t_außen -> ∞ | Eigenzeit τ normal", "Außen friert das Bild rotverschoben ein; innen wird der Weg unumkehrbar."),
    ("2. Hawking-Strahlung (Vakuum-Paare)", "Trennung virtueller Paare am Rand", "Verbindet Quantenvakuum und Gravitation; lässt Masse langsam abstrahlen."),
    ("3. 2D-Horizont-Holografie", "1 Bit pro 4 Planck-Flächen (A_H)", "Speichert alle 3D-Informationen auf der 2D-Grenzfläche (λ = 1,00).")
]

def show_event_horizon_physics():
    print("=== 🕳️⏳ MIKA EREIGNISHORIZONT-PHYSIK (ZEITDEHNUNG • HAWKING • HOLOGRAFIE | λ = 1,00) ===")
    for topic, law, desc in EVENT_HORIZON_PHYSICS:
        print(f"  • {topic:32s} | {law:34s} -> {desc}")

if __name__ == "__main__":
    show_event_horizon_physics()
