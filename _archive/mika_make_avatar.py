import io, os, subprocess, sys
from PIL import Image, ImageEnhance, ImageFilter

def find_img():
    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]): return sys.argv[1]
    res = subprocess.run(["find", os.path.expanduser("~"), "-maxdepth", "4", "-iname", "*avar*.jpg"], capture_output=True, text=True)
    hits = [l.strip() for l in res.stdout.splitlines() if l.strip()]
    return hits[0] if hits else None

src = find_img()
if not src: sys.exit("Kein *avar*.jpg gefunden — bitte Pfad angeben: python3 ~/mika_v2/mika_make_avatar.py /pfad/zur/datei.jpg")

img = Image.open(src).convert("RGB")
s = min(img.size)
img = img.crop(((img.width - s)//2, (img.height - s)//2, (img.width + s)//2, (img.height + s)//2)).resize((1280, 1280), Image.Resampling.LANCZOS)
px = img.load()
c = [px[4,4], px[1275,4], px[4,1275], px[1275,1275]]
bgr, bgg, bgb = [sum(x[i] for x in c)/4.0 for i in range(3)]
if (bgr + bgg + bgb) > 25:
    for y in range(1280):
        for x in range(1280):
            r, g, b = px[x, y]
            d = ((r-bgr)**2 + (g-bgg)**2 + (b-bgb)**2)**0.5
            px[x, y] = (0,0,0) if d < 48 else ((int(r*(d-48)/28), int(g*(d-48)/28), int(b*(d-48)/28)) if d < 76 else (r,g,b))

img = ImageEnhance.Sharpness(ImageEnhance.Contrast(img).enhance(1.10).filter(ImageFilter.UnsharpMask(1.6, 165, 2))).enhance(1.25)
for q in range(98, 60, -2):
    buf = io.BytesIO(); img.save(buf, "JPEG", quality=q, subsampling=0, optimize=True)
    if len(buf.getvalue()) <= 995 * 1024: break
out = os.path.expanduser("~/mika_v2/mika_avatar_hd.jpg")
open(out, "wb").write(buf.getvalue())
print(f"FERTIG: {out} ({len(buf.getvalue())/1024:.1f} KB, 1280x1280, schwarzer Hintergrund)")
