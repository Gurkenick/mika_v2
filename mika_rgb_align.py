from PIL import Image, ImageChops, ImageDraw

img = Image.open("/home/nick/mika_v2/earth_moon_both.jpg").convert("RGB").resize((800, 800))
# Zoom auf den rechten Mondrand (wo der gruene EPIC-Saum sichtbar ist)
crop = img.crop((330, 380, 480, 530)).resize((360, 360), Image.NEAREST)
r, g, b = crop.split()

# Besten Subpixel-/Pixel-Versatz (dx) fuer den Gruenkanal gegen Rot suchen
best_dx, min_diff = 0, 1e18
for dx in range(-12, 13):
    g_shift = ImageChops.offset(g, dx, 0)
    diff = sum(ImageChops.difference(r, g_shift).getdata())
    if diff < min_diff:
        min_diff, best_dx = diff, dx

aligned = Image.merge("RGB", (r, ImageChops.offset(g, best_dx, 0), b))

canvas = Image.new("RGB", (750, 420), (10, 14, 22))
canvas.paste(crop, (10, 10))
canvas.paste(aligned, (380, 10))
d = ImageDraw.Draw(canvas)
d.text((15, 378), "1. NASA EPIC ORIGINAL (Gruener Bewegungs-Saum)", fill=(120, 255, 160))
d.text((385, 378), f"2. MIKA RGB-KALIBRIERT (Versatz korrigiert: {best_dx} px)", fill=(130, 230, 255))

out = "/home/nick/mika_v2/mika_rgb_calibrated.png"
canvas.save(out)
print(f"RGB-Kanal-Kalibrierung fertig! Gemessener Gruen-Versatz: {best_dx} Pixel")
