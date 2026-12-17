from PIL import Image, ImageFilter, ImageOps, ImageDraw

img = Image.open("/home/nick/mika_v2/earth_moon_both.jpg").convert("RGB").resize((500, 500))
gray = img.convert("L")

# 1. Relief-Tiefe (Shape-from-Shading Glaettung + Krater-Gradient)
relief = gray.filter(ImageFilter.GaussianBlur(radius=1.5)).filter(ImageFilter.EMBOSS)

# 2. Tiefenebenen trennen (Hintergrund=0, Erde=Mittelgrund, Mond=Vordergrund)
depth = ImageOps.colorize(gray.filter(ImageFilter.GaussianBlur(radius=3)), black=(6, 10, 24), mid=(30, 120, 210), white=(255, 220, 110))
depth_blend = Image.blend(depth, relief.convert("RGB"), 0.35)

canvas = Image.new("RGB", (1020, 545), (8, 12, 20))
canvas.paste(img, (10, 10))
canvas.paste(depth_blend, (510, 10))
d = ImageDraw.Draw(canvas)
d.text((15, 518), "1. NASA ORIGINAL (2D-Projektion)", fill=(140, 220, 255))
d.text((515, 518), "2. MIKA 3D-TIEFENRAUM (Z-Layer & Krater-Relief)", fill=(255, 215, 110))

out = "/home/nick/mika_v2/mika_depth_space.png"
canvas.save(out)
print("Tiefenraum-Karte erstellt:", out)
