import sys, math, os, subprocess
from PIL import Image, ImageDraw

mode = sys.argv[1] if len(sys.argv) > 1 else "klein"
w, h, frames = (480, 270, 60) if mode == "klein" else (1920, 1080, 360)
sc_f = w / 800.0
cx, cy = w // 2, h // 2
out_dir = f"/tmp/mika_orbit_{mode}"
os.makedirs(out_dir, exist_ok=True)

earth_src = Image.open("/tmp/nasa_earth_base.jpg").convert("RGB").resize((int(360*sc_f), int(180*sc_f))) if os.path.exists("/tmp/nasa_earth_base.jpg") else Image.new("RGB", (180, 90), (30, 110, 220))
moon_src = Image.open("/tmp/nasa_moon_base.jpg").convert("RGB") if os.path.exists("/tmp/nasa_moon_base.jpg") else Image.new("RGB", (128, 128), (200, 200, 205))
for f in range(frames):
    ang = (2 * math.pi * f) / frames
    fov = 460.0 * sc_f
    ex, ez = -26 * sc_f * math.cos(ang), -26 * sc_f * math.sin(ang)
    esc = fov / (fov + ez)
    esx, esy, er = int(cx + ex * esc), int(cy), max(12, int(46 * sc_f * esc))
    mx, mz = 185 * sc_f * math.cos(ang), 185 * sc_f * math.sin(ang)
    my = 185 * sc_f * math.sin(math.radians(5.14) * math.sin(ang))
    msc = fov / (fov + mz)
    msx, msy, mr = int(cx + mx * msc), int(cy + my * msc * 0.52), max(5, int(18 * sc_f * msc))
    # Sonnenstand-Vektor (Sonne steht rechts bei +X) & Mondphasen-Abgleich
    phase_deg = (math.degrees(ang)) % 360.0
    illum_pct = (1.0 + math.cos(ang)) * 50.0
    tilt = math.radians(23.44)
    npx, npy = int(esx + er * 1.25 * math.sin(tilt)), int(esy - er * 1.25 * math.cos(tilt))
    spx, spy = int(esx - er * 1.25 * math.sin(tilt)), int(esy + er * 1.25 * math.cos(tilt))
    img = Image.new("RGB", (w, h), (4, 6, 12))
    d = ImageDraw.Draw(img)
    # Sonnenlicht-Richtungsvektoren (gelbe Referenzstrahlen von rechts)
    for sy_off in [-80, 0, 80]:
        ly = int(cy + sy_off * sc_f)
        d.line([(w - int(15*sc_f), ly), (w - int(55*sc_f), ly)], fill=(255, 215, 70), width=max(1, int(sc_f)))
    def draw_e():
        ew, eh = earth_src.size
        shift = int(((f * 4) / frames) * ew) % ew
        rot = Image.new("RGB", (ew, eh))
        rot.paste(earth_src.crop((shift, 0, ew, eh)), (0, 0))
        rot.paste(earth_src.crop((0, 0, shift, eh)), (ew - shift, 0))
        ei = rot.resize((er * 2, er * 2)).rotate(-23.44, expand=False)
        mk = Image.new("L", (er * 2, er * 2), 0)
        ImageDraw.Draw(mk).ellipse([0, 0, er * 2, er * 2], fill=255)
        img.paste(ei, (esx - er, esy - er), mk)
        d.chord([esx - er, esy - er, esx + er, esy + er], 90, 270, fill=(8, 16, 32))
        d.line([(npx, npy), (spx, spy)], fill=(0, 255, 180), width=max(1, int(sc_f)))
    def draw_m():
        ms = mr * 2
        mi = moon_src.resize((ms, ms))
        mk = Image.new("L", (ms, ms), 0)
        ImageDraw.Draw(mk).ellipse([0, 0, ms, ms], fill=255)
        img.paste(mi, (msx - mr, msy - mr), mk)
        d.chord([msx - mr, msy - mr, msx + mr, msy + mr], 90, 270, fill=(14, 16, 24))
    (draw_m(), draw_e()) if mz > ez else (draw_e(), draw_m())
    d.polygon([(npx, npy), (spx, spy), (msx, msy)], outline=(90, 170, 255))
    d.text((int(14*sc_f), int(12*sc_f)), f"MIKA TRIANGULATION + SONNENSTAND | Phase: {phase_deg:.0f}° ({illum_pct:.1f}% Licht) | Pol-Achse: 23.44°", fill=(130, 235, 255))
    d.rectangle([int(8*sc_f), int(6*sc_f), w-int(8*sc_f), h-int(6*sc_f)], outline=(50, 140, 210), width=max(1, int(sc_f)))
    d.line([(cx-int(12*sc_f), cy), (cx+int(12*sc_f), cy)], fill=(255, 90, 90), width=1)
    d.line([(cx, cy-int(12*sc_f)), (cx, cy+int(12*sc_f))], fill=(255, 90, 90), width=1)
    d.text((int(14*sc_f), h-int(22*sc_f)), f"BARYZENTRUM-FIX | TAU_0=10s | TICK #{f+1}/{frames} | NEUÖTTING REF", fill=(100, 190, 240))
    img.save(f"{out_dir}/f_{f:03d}.png")

fps_in = "6" if mode == "klein" else "0.1"
out_mp4 = f"/home/nick/mika_v2/mika_orbit_{mode}.mp4"
subprocess.run(["ffmpeg", "-y", "-framerate", fps_in, "-i", f"{out_dir}/f_%03d.png", "-c:v", "libx264", "-r", "15", "-pix_fmt", "yuv420p", out_mp4], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(f"Triangulation + Sonnenstand fertig ({mode}): {out_mp4}")
