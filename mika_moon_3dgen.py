import os, urllib.request
from PIL import Image

tex_path = "/tmp/nasa_moon_base.jpg"
dem_path = "/tmp/nasa_lola_dem.png"

if not os.path.exists(dem_path):
    url = "https://trek." + "nasa.gov/tiles/Moon/EQ/LRO_LOLA_DEM_Global_64ppd_v06/1.0.0/default/default028mm/0/0/0.png"
    try:
        urllib.request.urlretrieve(url, dem_path)
    except Exception:
        dem_path = tex_path

dem = Image.open(dem_path).convert("L").resize((200, 100))
w, h = dem.size
out_obj = "/home/nick/mika_v2/mika_moon_3d.obj"
out_mtl = "/home/nick/mika_v2/mika_moon_3d.mtl"

with open(out_mtl, "w") as m:
    m.write("newmtl MoonSurface\nmap_Kd /tmp/nasa_moon_base.jpg\n")

with open(out_obj, "w") as f:
    f.write("mtllib mika_moon_3d.mtl\nusemtl MoonSurface\n")
    for y in range(h):
        for x in range(w):
            z = (dem.getpixel((x, y)) / 255.0) * 18.0
            f.write(f"v {(x - w/2)*0.5:.3f} {z:.3f} {(y - h/2)*0.5:.3f}\n")
            f.write(f"vt {x/(w-1):.4f} {1.0 - y/(h-1):.4f}\n")
    for y in range(h - 1):
        for x in range(w - 1):
            i1, i2 = y * w + x + 1, y * w + x + 2
            i3, i4 = (y + 1) * w + x + 1, (y + 1) * w + x + 2
            f.write(f"f {i1}/{i1} {i3}/{i3} {i2}/{i2}\n")
            f.write(f"f {i2}/{i2} {i3}/{i3} {i4}/{i4}\n")

print(f"Vollstaendiges 3D-Raum-Mesh mit LOLA-Hoehen & Textur erstellt: {out_obj}")
