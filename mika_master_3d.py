import sys, math, os, time, subprocess
from PIL import Image, ImageDraw, ImageChops, ImageFilter

mode = sys.argv[1] if len(sys.argv) > 1 else "klein"
res = subprocess.check_output('DISPLAY=:0 xrandr | grep "*"', shell=True).decode().split()[0].split("x")
mw, mh = int(res[0]), int(res[1])
w, h, frames = (640, int(640*mh/mw), 60) if mode == "klein" else (mw, mh, 360)
sc_f = w / 1280.0
cx, cy = w // 2, h // 2
out_dir = f"/tmp/mika_master_{mode}"
os.makedirs(out_dir, exist_ok=True)

def drizzle(path, sz, fallback):
    if not os.path.exists(path): return Image.new("RGB", sz, fallback)
    b = Image.open(path).convert("RGB").resize(sz, Image.LANCZOS)
    acc = b.copy()
    for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
        acc = Image.blend(acc, ImageChops.offset(b, dx, dy).filter(ImageFilter.UnsharpMask(1.5, 150, 2)), 0.18)
    return acc

earth_src = drizzle("/tmp/nasa_earth_base.jpg", (int(480*sc_f), int(240*sc_f)), (30, 110, 220))
moon_src = drizzle("/tmp/nasa_moon_base.jpg", (256, 256), (200, 200, 205))
kp = open("/tmp/mika_space.cache").read().strip() if os.path.exists("/tmp/mika_space.cache") else "2.33"
ref_pip = Image.open("/home/nick/mika_v2/mika_drizzle_master.png").convert("RGB").resize((int(190*sc_f), int(190*sc_f)), Image.LANCZOS) if os.path.exists("/home/nick/mika_v2/mika_drizzle_master.png") else None
for f in range(frames):
    ang = (2 * math.pi * f) / frames
    fov = 720.0 * sc_f
    ex, ez = -38 * sc_f * math.cos(ang), -38 * sc_f * math.sin(ang)
    esc = fov / (fov + ez)
    esx, esy, er = int(cx + ex * esc), int(cy), max(16, int(72 * sc_f * esc))
    mx, mz = 290 * sc_f * math.cos(ang), 290 * sc_f * math.sin(ang)
    my = 290 * sc_f * math.sin(math.radians(5.14) * math.sin(ang))
    msc = fov / (fov + mz)
    msx, msy, mr = int(cx + mx * msc), int(cy + my * msc * 0.52), max(7, int(26 * sc_f * msc))
    illum = (1.0 + math.cos(ang)) * 50.0
    tilt = math.radians(23.44)
    npx, npy = int(esx + er * 1.25 * math.sin(tilt)), int(esy - er * 1.25 * math.cos(tilt))
    spx, spy = int(esx - er * 1.25 * math.sin(tilt)), int(esy + er * 1.25 * math.cos(tilt))
    img = Image.new("RGB", (w, h), (3, 5, 10))
    d = ImageDraw.Draw(img)
    for off in [-120, 0, 120]:
        ly = int(cy + off * sc_f)
        d.line([(w - int(20*sc_f), ly), (w - int(75*sc_f), ly)], fill=(255, 215, 70), width=max(1, int(sc_f)))
    def draw_e():
        ew, eh = earth_src.size
        sh = int(((f * 4) / frames) * ew) % ew
        rot = Image.new("RGB", (ew, eh))
        rot.paste(earth_src.crop((sh, 0, ew, eh)), (0, 0))
        rot.paste(earth_src.crop((0, 0, sh, eh)), (ew - sh, 0))
        ei = rot.resize((er * 2, er * 2), Image.LANCZOS).rotate(-23.44, expand=False)
        mk = Image.new("L", (er * 2, er * 2), 0)
        ImageDraw.Draw(mk).ellipse([0, 0, er * 2, er * 2], fill=255)
        img.paste(ei, (esx - er, esy - er), mk)
        d.chord([esx - er, esy - er, esx + er, esy + er], 90, 270, fill=(8, 16, 32))
        d.line([(npx, npy), (spx, spy)], fill=(0, 255, 180), width=max(1, int(sc_f)))
    def draw_m():
        ms = mr * 2
        mi = moon_src.resize((ms, ms), Image.LANCZOS)
        mk = Image.new("L", (ms, ms), 0)
        ImageDraw.Draw(mk).ellipse([0, 0, ms, ms], fill=255)
        img.paste(mi, (msx - mr, msy - mr), mk)
        d.chord([msx - mr, msy - mr, msx + mr, msy + mr], 90, 270, fill=(14, 16, 24))
    (draw_m(), draw_e()) if mz > ez else (draw_e(), draw_m())
    d.polygon([(npx, npy), (spx, spy), (msx, msy)], outline=(90, 170, 255))
    if ref_pip:
        px, py = w - ref_pip.width - int(22*sc_f), int(46*sc_f)
        img.paste(ref_pip, (px, py))
        d.rectangle([px-2, py-2, px+ref_pip.width+2, py+ref_pip.height+2], outline=(120, 230, 255), width=max(1, int(sc_f)))
        d.text((px, py+ref_pip.height+int(4*sc_f)), "NASA EPIC DRIZZLE-REF", fill=(120, 230, 255))
    d.rectangle([int(10*sc_f), int(8*sc_f), w-int(10*sc_f), h-int(8*sc_f)], outline=(50, 140, 210), width=max(1, int(sc_f)))
    d.text((int(20*sc_f), int(16*sc_f)), f"MIKA MASTER-3D [{w}x{h}] | Tau_0=10s Tick #{f+1}/{frames} | Mondlicht: {illum:.1f}% | Kp: {kp}", fill=(130, 235, 255))
    d.text((int(20*sc_f), h-int(26*sc_f)), "DRIZZLE-SHARP + POL-TRIANGULATION (23.44°) + SONNENVEKTOR | NEUÖTTING REF", fill=(100, 190, 240))
    img.save(f"{out_dir}/f_{f:03d}.png")

fps_in = "6" if mode == "klein" else "0.1"
out_mp4 = f"/home/nick/mika_v2/mika_master_3d_{mode}.mp4"
subprocess.run(["ffmpeg", "-y", "-framerate", fps_in, "-i", f"{out_dir}/f_%03d.png", "-c:v", "libx264", "-r", "15", "-pix_fmt", "yuv420p", out_mp4], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(f"Master-3D-Simulation bereit ({mode} {w}x{h}): {out_mp4}")
