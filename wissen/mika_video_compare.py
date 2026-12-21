import sys, os, subprocess
from PIL import Image, ImageChops, ImageEnhance, ImageDraw

vid_a = sys.argv[1] if len(sys.argv) > 1 else "/home/nick/mika_v2/test_ueberflug.mp4"
vid_b = sys.argv[2] if len(sys.argv) > 2 else ""

# 1. Wenn kein zweites Video angegeben ist, erzeugen wir eine zweite Perspektive (Schwenk) zum Vergleich
if not vid_b or not os.path.exists(vid_b):
    vid_b = "/home/nick/mika_v2/vergleich_perspektive.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-loop", "1", "-i", "/tmp/nasa_moon_base.jpg",
        "-vf", "scale=1280:720,crop=1024:512:x='t*25':y=80", "-t", "4", vid_b
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# 2. Vergleichs-Frames extrahieren & strukturelle Aehnlichkeit (SSIM) messen
res = subprocess.run([
    "ffmpeg", "-i", vid_a, "-i", vid_b,
    "-lavfi", "[0:v]scale=512:256[a];[1:v]scale=512:256[b];[a][b]ssim",
    "-f", "null", "-"
], capture_output=True, text=True)

ssim_line = [l for l in res.stderr.splitlines() if "All:" in l]
ssim_score = ssim_line[-1].split("All:")[1].split()[0] if ssim_line else "n/a"

# 3. Visuelle Differenzkarte (Bewegungs- & Parallaxen-Unterschied) bauen
subprocess.run(["ffmpeg", "-y", "-i", vid_a, "-vframes", "1", "-vf", "scale=512:256", "/tmp/f_a.jpg"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
subprocess.run(["ffmpeg", "-y", "-i", vid_b, "-vframes", "1", "-vf", "scale=512:256", "/tmp/f_b.jpg"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

img_a = Image.open("/tmp/f_a.jpg").convert("RGB")
img_b = Image.open("/tmp/f_b.jpg").convert("RGB")
diff = ImageEnhance.Brightness(ImageChops.difference(img_a, img_b)).enhance(3.5)

canvas = Image.new("RGB", (1044, 310), (10, 14, 22))
canvas.paste(img_a, (10, 10))
canvas.paste(diff, (522, 10))
d = ImageDraw.Draw(canvas)
d.text((15, 275), f"VIDEO A (Basis-Stream) | SSIM-Uebereinstimmung: {ssim_score}", fill=(120, 230, 255))
d.text((525, 275), "PARALLAXEN- & BEWEGUNGSDIFF (3.5x verstaerkt)", fill=(255, 180, 100))

out_img = "/home/nick/mika_v2/mika_diff_map.png"
canvas.save(out_img)
print(f"Video-Vergleich fertig! SSIM: {ssim_score} | Karte: {out_img}")
