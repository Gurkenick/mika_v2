import math, os, subprocess
from PIL import Image, ImageDraw

out_dir = "/tmp/mika_orbit_frames"
os.makedirs(out_dir, exist_ok=True)
w,h = 800,450
cx,cy = w//2, h//2
frames = 120

for f in range(frames):
    ang = (2 * math.pi * f) / frames
    incl = math.radians(5.14) * math.sin(ang)
    r = 170
    x = r * math.cos(ang)
    z = r * math.sin(ang)
    y = r * math.sin(incl)
    
    fov = 450.0
    scale = fov / (fov + z)
    sx = int(cx + x * scale)
    sy = int(cy + y * scale * 0.55)
    mr = max(4, int(12 * scale))
    
    img = Image.open("/home/nick/mika_v2/earth_moon_both.jpg").convert("RGB").resize((w, h))
    d = ImageDraw.Draw(img)
    
    # 3D-Orbit-ellipse als Referenzlinie
    for i in range(72):
        a1 = (2 * math.pi * i) / 72
        o1, o2 = r * math.cos(a1), r * math.sin(a1)
        oy = r * math.sin(math.radians(5.14) * math.sin(a1))
        sc = fov / (fov + o2)
        d.point((int(cx + o1 * sc), int(cy + oy * sc * 0.55)), fill=(45, 60, 90))
        
    def draw_earth():
        glow = 46
        d.ellipse([cx-glow, cy-glow, cx+glow, cy+glow], fill=(15, 40, 85))
        d.ellipse([cx-40, cy-40, cx+40, cy+40], fill=(25, 110, 215))
        d.chord([cx-40, cy-40, cx+40, cy+40], 90, 270, fill=(8, 18, 38))
        d.ellipse([cx-18, cy-20, cx-2, cy-5], fill=(60, 175, 105))
        d.ellipse([cx+5, cy+2, cx+22, cy+18], fill=(70, 185, 110))

    def draw_moon():
        d.ellipse([sx-mr, sy-mr, sx+mr, sy+mr], fill=(210, 215, 225))
        d.chord([sx-mr, sy-mr, sx+mr, sy+mr], 90, 270, fill=(30, 34, 45))
        d.line([(cx, cy), (sx, sy)], fill=(70, 90, 120), width=1)

    # 3D-Tiezensortierung (Z-Buffer): mond hinter oder vor der Erde
    if z > 0:
        draw_moon()
        draw_earth()
    else:
        draw_earth()
        draw_moon()
        
    days = (f / frames) * 29.53
    ticks = int((days * 86400) // 10)
    d.text((20, 18), f"MIKA 3D-ORBIT-SIMULATION | Tau_0=10s | Tick #+0{ticks}", fill=(120, 230, 255))
    d.text((20, 415), f"Mondzyklus: {days:.1f} Tage | Bahnneigung: 5.14 Deg | 3D-Tiefenkoordinate Z: {-z:.0f}", fill=(170, 190, 220))
    img.save(f"{out_dir}/f_{f:03d}.png")

out_mp4 = "/home/nick/mika_v2/mika_nasa_orbit_3d.mp4"
subprocess.run(["ffmpeg", "-y", "-framerate", "24", "-i", f"{out_dir}/f_%03d.png", "-c:v", "libx264", "-pix_fmt", "yuv420p", out_mp4], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("3D-Orbit-Video bereit:", out_mp4)
