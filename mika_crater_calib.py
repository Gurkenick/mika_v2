import os
from PIL import Image, ImageFilter, ImageDraw, ImageChops

base_path = "/tmp/nasa_moon_base.jpg"
if not os.path.exists(base_path):
    print("Bitte zuerst mika_moon_hud.py ausfuehren.")
    exit(1)

ref = Image.open(base_path).convert("RGB").resize((600, 420))
gray = ref.convert("L")

# 1. Kleine Krater (hohe lokale Kontrast-Spitzen) detektieren
edges = gray.filter(ImageFilter.FIND_EDGES)
craters = []
w, h = edges.size
for y in range(20, h - 20, 12):
    for x in range(20, w - 20, 12):
        val = edges.getpixel((x, y))
        if val > 185:
            craters.append((val, x, y))

craters.sort(reverse=True)
top_craters = craters[:12]

# 2. Gegenkalibrierung: Parameter gegen die Kraterkanten optimieren
blurred = ref.filter(ImageFilter.GaussianBlur(radius=2.4))
best_err = 999.0
best_pct = 150
best_img = blurred

for pct in range(120, 320, 20):
    cand = blurred.filter(ImageFilter.UnsharpMask(radius=2.4, percent=pct, threshold=1))
    # Fehler gezielt an den Krater-Referenzpunkten messen
    err = sum(
        sum(abs(ref.getpixel((cx, cy))[c] - cand.getpixel((cx, cy))[c]) for c in range(3))
        for _, cx, cy in top_craters
    ) / (len(top_craters) * 3)
    if err < best_err:
        best_err = err
        best_pct = pct
        best_img = cand

# 3. Referenzkrater im Ergebnisbild markieren
vis = best_img.copy()
draw = ImageDraw.Draw(vis)
for _, cx, cy in top_craters:
    draw.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], outline=(0, 255, 170), width=1)
    draw.point((cx, cy), fill=(255, 80, 80))

canvas = Image.new("RGB", (620, 480), (10, 14, 22))
canvas.paste(vis, (10, 10))
d_can = ImageDraw.Draw(canvas)
d_can.text((15, 438), f"MIKA KRATER-GEGENKALIBRIERUNG | {len(top_craters)} Referenz-Krater erfasst", fill=(0, 255, 170))
d_can.text((15, 458), f"Optimale Gegen-Schaerfung: {best_pct}% | Krater-Restfehler: {best_err:.2f} / 255", fill=(160, 210, 255))

out_path = "/home/nick/mika_v2/mika_crater_calib.png"
canvas.save(out_path)
print(f"Krater-Kalibrierung fertig! Optimal: {best_pct}% | Restfehler: {best_err:.2f}")
