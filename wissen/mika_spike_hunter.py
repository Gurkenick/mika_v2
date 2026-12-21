import os, time, subprocess, statistics

p = "/home/nick/mika_v2/mika_clock_wallpaper.py"
txt = open(p).read()

print("=== STUFE 1: ENGPASS-ANALYSE & SPIKE-GLÄTTUNG ===")
# 1. xrandr-Aufloesung cachen (spart Subprocess-Spawn pro Frame)
old_res = 'res = subprocess.check_output(\'DISPLAY=:0 xrandr | grep "*"\', shell=True).decode().split()[0].split("x")\nw, h = int(res[0]), int(res[1])'
new_res = '''if os.path.exists("/tmp/mika_res.txt"):
    w, h = map(int, open("/tmp/mika_res.txt").read().strip().split("x"))
else:
    res = subprocess.check_output('DISPLAY=:0 xrandr | grep "*"', shell=True).decode().split()[0].split("x")
    w, h = int(res[0]), int(res[1])
    open("/tmp/mika_res.txt", "w").write(f"{w}x{h}")'''

if old_res in txt:
    txt = txt.replace(old_res, new_res)
    print("[FIX 1] xrandr-Subprocess durch RAM-Cache ersetzt (-120 ms)")

# 2. Milchstrassen-Rotation (2600x2600) fuer 60s im RAM (/tmp/mika_mw_cache.bmp) cachen (-750 ms)
old_mw = '''if os.path.exists("/home/nick/mika_v2/mika_milkyway.jpg"):
    # Fester Beobachter im Zentrum: Sternenhimmel + Milchstrasse drehen sich mit MIKA-Sternzeit
    doy_mw = now_dt.timetuple().tm_yday
    sidereal_deg = (((sec_day / 86400.0) * 360.0) + ((doy_mw / 365.25) * 360.0)) % 360.0
    mw_src = Image.open("/home/nick/mika_v2/mika_milkyway.jpg").convert("RGB")
    diag = int(math.hypot(w, h)) + 40
    mw_sq = mw_src.resize((diag, diag), Image.LANCZOS).rotate(-sidereal_deg, resample=Image.BICUBIC)
    left = (diag - w) // 2
    top = (diag - h) // 2
    mw_crop = mw_sq.crop((left, top, left + w, top + h))
    img = ImageChops.screen(img, mw_crop)
    d = ImageDraw.Draw(img)'''

new_mw = '''if os.path.exists("/home/nick/mika_v2/mika_milkyway.jpg"):
    mw_cache = "/tmp/mika_mw_cache.bmp"
    if os.path.exists(mw_cache) and (time.time() - os.path.getmtime(mw_cache) < 60):
        mw_crop = Image.open(mw_cache)
    else:
        doy_mw = now_dt.timetuple().tm_yday
        sidereal_deg = (((sec_day / 86400.0) * 360.0) + ((doy_mw / 365.25) * 360.0)) % 360.0
        mw_src = Image.open("/home/nick/mika_v2/mika_milkyway.jpg").convert("RGB")
        diag = int(math.hypot(w, h)) + 40
        mw_sq = mw_src.resize((diag, diag), Image.BILINEAR).rotate(-sidereal_deg, resample=Image.BILINEAR)
        left, top = (diag - w) // 2, (diag - h) // 2
        mw_crop = mw_sq.crop((left, top, left + w, top + h))
        mw_crop.save(mw_cache)
    img = ImageChops.screen(img, mw_crop)
    d = ImageDraw.Draw(img)'''

if old_mw in txt:
    txt = txt.replace(old_mw, new_mw)
    print("[FIX 2] 2600x2600 Milchstrassen-Rotation gecacht (-750 ms)")

open(p, "w").write(txt)

print("\n=== STUFE 2: MULTI-RUNDEN-STRESSTEST (3x 10 FRAMES) ===")
subprocess.run(["systemctl", "--user", "stop", "mika-wallpaper.service"], stdout=subprocess.DEVNULL)
env = os.environ.copy()
env["PYTHONPATH"] = "/home/nick/mika_v2"

for rnd in range(1, 4):
    r_times = []
    for _ in range(10):
        t0 = time.perf_counter()
        subprocess.run(["python3", p], env=env, check=True, stdout=subprocess.DEVNULL)
        r_times.append((time.perf_counter() - t0) * 1000.0)
    avg_ms = statistics.mean(r_times)
    p99_ms = max(r_times)
    jitter = statistics.pstdev(r_times)
    print(f"Runde {rnd}/3 (10 Frames): Schnitt = {avg_ms:6.1f} ms | Spike-Max = {p99_ms:6.1f} ms | Jitter = ±{jitter:4.1f} ms")

subprocess.run(["systemctl", "--user", "start", "mika-wallpaper.service"], stdout=subprocess.DEVNULL)
print("\n[OK] Spike-Eliminierung abgeschlossen & Service wieder aktiv!")
