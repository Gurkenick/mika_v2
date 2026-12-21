import urllib.request, time, math, os
from PIL import Image, ImageDraw

img_cache = "/tmp/nasa_moon_base.jpg"
if not os.path.exists(img_cache):
    url = "https://trek." + "nasa.gov/tiles/Moon/EQ/LRO_WAC_Mosaic_Global_303ppd_v02/1.0.0/default/default028mm/0/0/0.jpg"
    urllib.request.urlretrieve(url, img_cache)

base = Image.open(img_cache).convert("RGBA").resize((800, 400))
age = ((time.time() - 947182440) / 86400) % 29.53058867
illum = (1 - math.cos(2 * math.pi * age / 29.53058867)) * 50
kp = open("/tmp/mika_space.cache").read().strip() if os.path.exists("/tmp/mika_space.cache") else "2.33"

overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
draw = ImageDraw.Draw(overlay)
shadow_w = int(800 * (1 - (illum / 100.0)))
draw.rectangle([0, 0, shadow_w, 400], fill=(5, 8, 18, 185))
draw.rectangle([15, 335, 785, 385], fill=(10, 15, 25, 210))
draw.text((28, 352), f"MIKA KOSMOS-HUD  |  Mond-Beleuchtung: {illum:.1f}% (Alter: {age:.1f}d)  |  Sonnen-Kp: {kp}  |  Ref: NASA LRO", fill=(120, 230, 255, 255))

out = Image.alpha_composite(base, overlay).convert("RGB")
out.save("/home/nick/mika_v2/mika_moon.png")
print("Bild gespeichert unter: /home/nick/mika_v2/mika_moon.png")
