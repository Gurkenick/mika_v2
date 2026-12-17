import time, math, os
from PIL import Image, ImageFilter, ImageDraw, ImageChops

base_path = "/tmp/nasa_moon_base.jpg"
if not os.path.exists(base_path):
    print("Bitte zuerst mika_moon_hud.py ausfuehren.")
    exit(1)

# 1. Referenz-Kachel (500x380) laden
ref = Image.open(base_path).convert("RGB").resize((500, 380))

# 2. Atmosphaerische / Optische Unschaerfe (PSF-Simulation)
blurred = ref.filter(ImageFilter.GaussianBlur(radius=2.6))

# 3. Inverses Herausrechnen (Unsharp-Mask / Deconvolution-Approximation)
restored = blurred.filter(ImageFilter.UnsharpMask(radius=2.8, percent=240, threshold=2))

# 4. Restfehler (Differenz zur echten NASA-Referenz) berechnen
diff = ImageChops.difference(ref, restored)
err_val = sum(sum(p) for p in diff.getdata()) / (500 * 380 * 3)

# 5. Vergleichs-HUD bauen (Links: Unscharf | Rechts: Kalibriert & Geschaerft)
canvas = Image.new("RGB", (1020, 450), (10, 14, 22))
canvas.paste(blurred, (10, 10))
canvas.paste(restored, (510, 10))

draw = ImageDraw.Draw(canvas)
draw.text((20, 398), "1. ROH-SENSOR / ATMOSPHAERE (PSF-Unschaerfe Radius 2.6px)", fill=(255, 160, 120))
draw.text((520, 398), f"2. MIKA DEBLUR-KALIBRIERUNG (Restfehler: {err_val:.2f} / 255)", fill=(120, 240, 180))
draw.text((20, 422), "Planeten-Referenz (Neuötting): Mond ~31.0' | Venus ~14\" | Jupiter ~44\" | Mars ~6\" | Saturn ~18\"", fill=(160, 190, 220))

out_path = "/home/nick/mika_v2/mika_deblur_vergleich.png"
canvas.save(out_path)
print(f"Kalibrierung fertig! Restfehler: {err_val:.2f} | Bild: {out_path}")
