import fcntl, sys
_lock_fp = open("/tmp/mika_clock_wallpaper.lock", "w")
try:
    fcntl.flock(_lock_fp, fcntl.LOCK_EX | fcntl.LOCK_NB)
except IOError:
    sys.exit(0)

_prev_frame = None
_dizzel_mask = None
import re
import os, sys
if os.path.exists("/tmp/mika_gaming.lock"): sys.exit(0)
import numpy as np
import math, os, time, subprocess, mika_weather_layer
from PIL import ImageChops
from datetime import datetime
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance

def render_once():
    def load_mika_secret():
        cfg = {"MIKA_CITY": "SECTOR-48N", "MIKA_LAT": "0.00", "MIKA_LON": "0.00"}
        sf = os.path.expanduser("~/.mika_secret.env")
        if os.path.exists(sf):
            for ln in open(sf):
                if "=" in ln and not ln.strip().startswith("#"):
                    k, v = ln.strip().split("=", 1)
                    cfg[k.strip()] = v.strip().strip('"').strip("'")
        return cfg
    
    _sec = load_mika_secret()
    if os.path.exists("/tmp/mika_res.txt"):
        w, h = map(int, open("/tmp/mika_res.txt").read().strip().split("x"))
    else:
        res = subprocess.check_output('DISPLAY=:0 xrandr | grep "*"', shell=True).decode().split()[0].split("x")
        w, h = int(res[0]), int(res[1])
        open("/tmp/mika_res.txt", "w").write(f"{w}x{h}")
    sc_f, cx, cy = w / 1280.0, w // 2, h // 2
    now_dt = datetime.now()
    sec_day = now_dt.hour * 3600 + now_dt.minute * 60 + now_dt.second
    clock_ang = ((sec_day / 86400.0) * 2 * math.pi) - math.pi
    age = ((time.time() - 947182440) / 86400.0) % 29.53058867
    moon_ang = (age / 29.53058867) * 2 * math.pi
    illum = (1.0 - math.cos(moon_ang)) * 50.0
    tick = int((time.time() - 1767225600.0) // 10.0)
    def apply_term(p, glow=False):
        sz = p.size[0]; n = ImageEnhance.Brightness(p).enhance(0.16)
        if glow:
            l = ImageEnhance.Contrast(p.convert("L")).enhance(2.8).point(lambda v: 255 if v > 195 else 0)
            n.paste((255, 200, 95), mask=l.filter(ImageFilter.GaussianBlur(1)))
        g = Image.new("L", (sz, sz), 0); gd = ImageDraw.Draw(g)
        for x in range(sz): gd.line([(x, 0), (x, sz)], fill=int(max(0, min(255, ((x - sz*0.34)/(sz*0.28))*255))))
        return Image.composite(p, n, g.filter(ImageFilter.GaussianBlur(max(2, int(sz*0.05)))))
    img = Image.new("RGB", (w, h), (0, 0, 0)); d = ImageDraw.Draw(img); r_dial = int(310 * sc_f)
    d.ellipse([cx - r_dial, cy - r_dial, cx + r_dial, cy + r_dial], outline=(25, 55, 90), width=max(1, int(sc_f)))
    for hr, lbl in [(0, "00h"), (6, "06h"), (12, "12h SONNE"), (18, "18h")]:
        a = ((hr / 24.0) * 2 * math.pi) - math.pi
        d.text((int(cx + (r_dial + 26*sc_f)*math.cos(a)) - int(14*sc_f), int(cy + (r_dial + 14*sc_f)*math.sin(a)) - int(6*sc_f)), lbl, fill=(80, 145, 205))
    # Sanft leuchtender Zeit-Stern auf der Kreisbahn statt hartem Zeiger
    st_x = int(cx + r_dial * math.cos(clock_ang))
    st_y = int(cy + r_dial * math.sin(clock_ang))
    sr_t = max(14, int(22 * sc_f))
    star_ov = Image.new("RGB", (sr_t * 2, sr_t * 2), (0, 0, 0))
    sd_t = ImageDraw.Draw(star_ov)
    sd_t.ellipse([sr_t//2, sr_t//2, sr_t + sr_t//2, sr_t + sr_t//2], fill=(95, 195, 255))
    sd_t.line([(2, sr_t), (sr_t * 2 - 2, sr_t)], fill=(180, 230, 255), width=max(1, int(1.5 * sc_f)))
    sd_t.line([(sr_t, 2), (sr_t, sr_t * 2 - 2)], fill=(180, 230, 255), width=max(1, int(1.5 * sc_f)))
    star_ov = star_ov.filter(ImageFilter.GaussianBlur(max(2, int(3.5 * sc_f))))
    ImageDraw.Draw(star_ov).ellipse([sr_t - 2, sr_t - 2, sr_t + 2, sr_t + 2], fill=(255, 252, 245))
    sx0, sy0 = max(0, st_x - sr_t), max(0, st_y - sr_t)
    sx1, sy1 = min(w, st_x + sr_t), min(h, st_y + sr_t)
    if sx1 > sx0 and sy1 > sy0:
        sc_crop = star_ov.crop((sx0 - (st_x - sr_t), sy0 - (st_y - sr_t), sx1 - (st_x - sr_t), sy1 - (st_y - sr_t)))
        img.paste(ImageChops.screen(img.crop((sx0, sy0, sx1, sy1)), sc_crop), (sx0, sy0))
    if os.path.exists("/home/nick/mika_v2/mika_milkyway.jpg"):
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
        d = ImageDraw.Draw(img)
    
    # Atom-Orbital-Ringe in mehreren Winkeln um (cx, cy)
    orb_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rx_o, ry_o = int(285 * sc_f), int(105 * sc_f)
    for ang_o, col_o in [(-32, (80, 180, 255, 85)), (32, (110, 220, 255, 85)), (90, (70, 150, 230, 65))]:
        ring = Image.new("RGBA", (rx_o*2 + 20, ry_o*2 + 20), (0, 0, 0, 0))
        ImageDraw.Draw(ring).ellipse([10, 10, rx_o*2 + 10, ry_o*2 + 10], outline=col_o, width=max(1, int(2*sc_f)))
        rot_r = ring.rotate(ang_o, expand=True, resample=Image.BICUBIC)
        orb_layer.alpha_composite(rot_r, (cx - rot_r.width // 2, cy - rot_r.height // 2))
    img = Image.alpha_composite(img.convert("RGBA"), orb_layer).convert("RGB")
    d = ImageDraw.Draw(img)
    er, mr = int(95 * sc_f), int(24 * sc_f)
    mx, my = int(cx + int(235 * sc_f) * math.cos(moon_ang)), int(cy + int(130 * sc_f) * math.sin(moon_ang))
    # 1. Volle, runde 3D-Erdkugel mit Bayer-Dizzel & weichem Tag/Nacht-Restlicht
    doy = now_dt.timetuple().tm_yday
    year_ang = (2.0 * math.pi * (doy - 80)) / 365.25
    axial_tilt = -23.44 * math.cos(year_ang)
    sun_ang = ((sec_day / 86400.0) * 2.0 * math.pi) - math.pi
    decl_y = -0.35 * math.sin(year_ang)
    lx, ly, lz = math.sin(sun_ang), -math.cos(sun_ang) + decl_y, 0.55
    lnorm = math.sqrt(lx*lx + ly*ly + lz*lz)
    lx, ly, lz = lx / lnorm, ly / lnorm, lz / lnorm
    
    # Volle Erd-Basiskarte aus nasa_earth_clean.jpg (ohne Beschneidung) + 4K-Wolken
    etex_cache = "/tmp/mika_etex_cache.bmp"
    if os.path.exists(etex_cache) and (time.time() - os.path.getmtime(etex_cache) < 600):
        e_tex = Image.open(etex_cache)
    else:
        e_raw = Image.open("/home/nick/mika_v2/earth_bluemarble.jpg").convert("RGB").resize((2048, 1024), Image.LANCZOS)
        e_sharp = e_raw.filter(ImageFilter.UnsharpMask(radius=1.1, percent=135, threshold=2))
        arr_e = np.array(e_sharp, dtype=np.float32)
    
        is_ocean = (arr_e[:, :, 2] > arr_e[:, :, 0] * 1.25) & (arr_e[:, :, 2] > 35.0)
        yy_o, xx_o = np.mgrid[0:1024, 0:2048].astype(np.float32)
        lon_o = (xx_o / 2048.0) * 2.0 * np.pi
        lat_o = ((yy_o / 1024.0) - 0.5) * np.pi
    
        psi = (
            np.sin(lat_o * 5.0 + 0.4 * np.sin(lon_o * 3.0)) * np.cos(lon_o * 2.0)
            + 0.35 * np.sin(lon_o * 9.0 + lat_o * 11.0 + (sec_day / 86400.0) * 6.28)
        )
        currents = np.exp(-((np.abs(psi) - 0.42) ** 2) / 0.014) * (np.cos(lat_o) ** 2) * 0.45
    
        arr_e[is_ocean, 0] = np.clip(arr_e[is_ocean, 0] * 0.72 + currents[is_ocean] * 26.0, 0, 255)
        arr_e[is_ocean, 1] = np.clip(arr_e[is_ocean, 1] * 0.92 + currents[is_ocean] * 58.0, 0, 255)
        arr_e[is_ocean, 2] = np.clip(arr_e[is_ocean, 2] * 1.18 + currents[is_ocean] * 75.0, 0, 255)
        e_ocean_fx = Image.fromarray(arr_e.astype(np.uint8), "RGB")
    
        cl_file = "/home/nick/mika_v2/earth_clouds_4k.png"
        if os.path.exists(cl_file):
            c_raw = Image.open(cl_file).convert("RGB").resize((2048, 1024), Image.LANCZOS)
            c_arr = np.array(c_raw, dtype=np.float32) / 255.0
            c_arr = np.clip((c_arr ** 1.12) * 1.18, 0.0, 1.0) * 255.0
            c_raw = Image.fromarray(c_arr.astype(np.uint8), "RGB")
            e_tex = ImageChops.screen(e_ocean_fx, Image.blend(Image.new("RGB", (2048, 1024), (0, 0, 0)), c_raw, 0.62))
        else:
            e_tex = e_ocean_fx
        e_tex.save(etex_cache)
    
    tw, th = e_tex.size
    tex_arr = np.array(e_tex, dtype=np.float32)
    lon_off = (sec_day / 86400.0) * 2.0 * math.pi
    tilt_rad = math.radians(axial_tilt)
    ct, st = math.cos(tilt_rad), math.sin(tilt_rad)
    
    diam = er * 2
    s_diam = diam * 2
    s_er = er * 2
    yy, xx = np.mgrid[0:s_diam, 0:s_diam]
    nx = (xx - s_er + 0.5) / max(1.0, s_er)
    ny = (yy - s_er + 0.5) / max(1.0, s_er)
    r2 = nx * nx + ny * ny
    inside = r2 <= 1.0
    nz = np.sqrt(np.clip(1.0 - r2, 0.0, 1.0))
    
    rx = nx * ct - ny * st
    ry = nx * st + ny * ct
    lat = np.arcsin(np.clip(ry, -1.0, 1.0))
    lon = (np.arctan2(rx, nz + 1e-5) + lon_off) % (2.0 * math.pi)
    
    u = np.clip((lon / (2.0 * math.pi)) * (tw - 1), 0, tw - 1).astype(np.int32)
    v = np.clip(((lat + np.pi / 2.0) / np.pi) * (th - 1), 0, th - 1).astype(np.int32)
    rgb = tex_arr[v, u]
    
    bayer4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], dtype=np.float32)
    dith = ((bayer4[yy & 3, xx & 3] - 7.5) / 16.0) * 0.08
    
    dot = nx * lx + ny * ly + nz * lz
    t = np.clip((dot + 0.75 + dith * 0.5) / 1.50, 0.0, 1.0)
    smooth_t = t * t * (3.0 - 2.0 * t)
    shade = (0.44 + 0.56 * smooth_t) * (0.62 + 0.38 * (nz ** 0.36))
    
    out_arr = np.zeros((s_diam, s_diam, 3), dtype=np.uint8)
    out_arr[inside, 0] = np.clip(rgb[inside, 0] * shade[inside], 0, 255).astype(np.uint8)
    out_arr[inside, 1] = np.clip(rgb[inside, 1] * shade[inside], 0, 255).astype(np.uint8)
    out_arr[inside, 2] = np.clip(rgb[inside, 2] * shade[inside] * 1.05, 0, 255).astype(np.uint8)
    
    # Herunterskalieren mit LANCZOS + zweistufige Kristall-Schaerfung (wie PiP oben rechts)
    ei = Image.fromarray(out_arr, "RGB").resize((diam, diam), Image.LANCZOS)
    ei = ei.filter(ImageFilter.UnsharpMask(radius=0.7, percent=110, threshold=2))
    
    ss = 8
    mk_hi = Image.new("L", (diam * ss, diam * ss), 0)
    ImageDraw.Draw(mk_hi).ellipse([ss, ss, diam * ss - ss, diam * ss - ss], fill=255)
    mk_8x = mk_hi.resize((diam, diam), Image.LANCZOS)
    # Farb-, Helligkeits- & Wolken-Kontrast-Abgleich mit dem oberen rechten Bild (mika_drizzle_master.png)
    # Dynamisches Live-Zoom-Auge auf den Ziel-Sektor oben rechts
    ps = int(168 * sc_f)
    lat_z, lon_z = float(_sec["MIKA_LAT"]), float(_sec["MIKA_LON"])
    zcx = int(((lon_z + 180.0) / 360.0) * tw)
    zcy = int(((90.0 - lat_z) / 180.0) * th)
    z_span = 260
    zx0, zy0 = max(0, min(tw - z_span*2, zcx - z_span)), max(0, min(th - z_span*2, zcy - z_span))
    zoom_crop = e_tex.crop((zx0, zy0, zx0 + z_span*2, zy0 + z_span*2)).resize((ps, ps), Image.LANCZOS)
    zoom_crop = zoom_crop.filter(ImageFilter.UnsharpMask(radius=1.0, percent=145, threshold=2))
    
    # Tag-Nacht-Helligkeit & Radar-Puls (bei aktivem Daten-Schleier ausgeblendet)
    lat_r_z = math.radians(lat_z)
    decl_r_z = math.radians(-23.44 * math.cos((2.0 * math.pi * (now_dt.timetuple().tm_yday - 80)) / 365.25))
    ha_r_z = math.radians(((sec_day / 86400.0) * 360.0) - 180.0)
    s_el_z = math.degrees(math.asin(max(-1.0, min(1.0, math.sin(lat_r_z)*math.sin(decl_r_z) + math.cos(lat_r_z)*math.cos(decl_r_z)*math.cos(ha_r_z)))))
    zoom_crop = ImageEnhance.Brightness(zoom_crop).enhance(0.48 + 0.52 * max(0.0, min(1.0, (s_el_z + 18.0) / 36.0)))
    zd = ImageDraw.Draw(zoom_crop)
    if not os.path.exists("/tmp/mika_privacy.lock"):
        pr = int((4 + (tick % 6) * 2.5) * sc_f)
        zd.ellipse([ps//2 - pr, ps//2 - pr, ps//2 + pr, ps//2 + pr], outline=(110, 230, 255), width=1)
        zd.ellipse([ps//2 - 2, ps//2 - 2, ps//2 + 2, ps//2 + 2], fill=(255, 210, 90))
    
    pmk = Image.new("L", (ps, ps), 0)
    ImageDraw.Draw(pmk).ellipse([4, 4, ps - 4, ps - 4], fill=255)
    pmk = pmk.filter(ImageFilter.GaussianBlur(3))
    pip_clean = Image.composite(zoom_crop, Image.new("RGB", (ps, ps), (0, 0, 0)), pmk)
    px, py = w - ps - int(28 * sc_f), int(36 * sc_f)
    bg_p = img.crop((px, py, px + ps, py + ps))
    img.paste(ImageChops.screen(bg_p, pip_clean), (px, py))
    if os.path.exists("/tmp/mika_sun.jpg"):
        sr = int(92 * sc_f)
        raw_sun = Image.open("/tmp/mika_sun.jpg").convert("RGB")
        sw, sh = raw_sun.size
        # Unteren NASA-Datumsbalken abschneiden & weiche Kreismaske anlegen
        sun = raw_sun.crop((0, 0, sw, int(sh * 0.94))).resize((sr*2, sr*2), Image.LANCZOS)
        smk = Image.new("L", (sr*2, sr*2), 0)
        ImageDraw.Draw(smk).ellipse([4, 4, sr*2-4, sr*2-4], fill=255)
        smk = smk.filter(ImageFilter.GaussianBlur(6))
        sun_clean = Image.composite(sun, Image.new("RGB", (sr*2, sr*2), (0, 0, 0)), smk)
    
        # Kontinuierlicher Durchlauf am Stueck: gleitet rechts komplett raus und links wieder rein
        total_span = w + sr * 2
        sx = int(((sec_day / 86400.0) * total_span) - sr * 2)
        sy = int(75 * sc_f)
        x0, x1 = max(0, sx), min(w, sx + sr * 2)
        if x1 > x0:
            part = sun_clean.crop((x0 - sx, 0, x1 - sx, sr * 2))
            bg_c = img.crop((x0, sy, x1, sy + sr * 2))
            img.paste(ImageChops.screen(bg_c, part), (x0, sy))
            # TV-Optik-Trick 2: Weicher Kamera-Bloom & anamorpher TV-Lens-Flare
            sun_cx, sun_cy = sx + sr, sy + sr
            if -sr < sun_cx < w + sr:
                flare_w, flare_h = int(sr * 5.2), max(4, int(10 * sc_f))
                flare = Image.new("RGB", (flare_w, flare_h), (0, 0, 0))
                fd = ImageDraw.Draw(flare)
                for i in range(flare_w // 2):
                    fade = (1.0 - (i / (flare_w / 2))) ** 2.6
                    col_f = (int(255 * fade * 0.55), int(185 * fade * 0.55), int(75 * fade * 0.55))
                    fd.line([(flare_w // 2 - i, flare_h // 2), (flare_w // 2 + i, flare_h // 2)], fill=col_f, width=max(1, flare_h // 3))
                flare = flare.filter(ImageFilter.GaussianBlur(max(2, int(4 * sc_f))))
                fx0, fy0 = max(0, sun_cx - flare_w // 2), max(0, sun_cy - flare_h // 2)
                fx1, fy1 = min(w, sun_cx + flare_w // 2), min(h, sun_cy + flare_h // 2)
                if fx1 > fx0 and fy1 > fy0:
                    f_part = flare.crop((fx0 - (sun_cx - flare_w // 2), 0, fx1 - (sun_cx - flare_w // 2), fy1 - fy0))
                    img.paste(ImageChops.screen(img.crop((fx0, fy0, fx1, fy1)), f_part), (fx0, fy0))
    if os.path.exists("/home/nick/mika_v2/mika_drizzle_master.png"):
        ps = int(168 * sc_f)
        pip = Image.open("/home/nick/mika_v2/mika_drizzle_master.png").convert("RGB").resize((ps, ps), Image.LANCZOS)
        pmk = Image.new("L", (ps, ps), 0)
        ImageDraw.Draw(pmk).ellipse([4, 4, ps - 4, ps - 4], fill=255)
        pmk = pmk.filter(ImageFilter.GaussianBlur(3))
        pip_clean = Image.composite(pip, Image.new("RGB", (ps, ps), (0, 0, 0)), pmk)
        px, py = w - ps - int(28 * sc_f), int(36 * sc_f)
        bg_p = img.crop((px, py, px + ps, py + ps))
        img.paste(ImageChops.screen(bg_p, pip_clean), (px, py))
        if os.path.exists("/tmp/mika_sun.jpg"):
            msr = int(22 * sc_f)
            msun = sun_clean.resize((msr * 2, msr * 2), Image.LANCZOS)
            mang = ((sec_day / 86400.0) * 2 * math.pi) - math.pi / 2
            msx = int(px + ps // 2 + int(96 * sc_f) * math.cos(mang) - msr)
            msy = int(py + ps // 2 + int(96 * sc_f) * math.sin(mang) - msr)
            mx0, my0 = max(0, msx), max(0, msy)
            mx1, my1 = min(w, msx + msr * 2), min(h, msy + msr * 2)
            if mx1 > mx0 and my1 > my0:
                mpart = msun.crop((mx0 - msx, my0 - msy, mx1 - msx, my1 - msy))
                mbg = img.crop((mx0, my0, mx1, my1))
                img.paste(ImageChops.screen(mbg, mpart), (mx0, my0))
    
    if os.path.exists("/tmp/mika_privacy.lock"):
        import hashlib
        v_ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        vd = ImageDraw.Draw(v_ov)
        for col_i in range(0, w, int(110 * sc_f)):
            seed_str = hashlib.md5(f"{col_i}:{tick}".encode()).hexdigest()
            for row_i in range(4):
                vy = int(((tick * 14 + col_i * 3 + row_i * 190) % h))
                vd.text((col_i + 12, vy), f"0x{seed_str[row_i*4:row_i*4+4].upper()}", fill=(70, 210, 255, 38))
        img = Image.alpha_composite(img.convert("RGBA"), v_ov).convert("RGB")
        d = ImageDraw.Draw(img)
    
    w_txt = open("/tmp/mika_weather.txt").read().strip() if os.path.exists("/tmp/mika_weather.txt") else "Wetter lädt..."
    s_txt = open("/tmp/mika_status.txt").read().strip() if os.path.exists("/tmp/mika_status.txt") else "Bereit"
    ag_txt = open("/tmp/mika_agent_status.txt").read().strip() if os.path.exists("/tmp/mika_agent_status.txt") else "AGENT:INIT"
    pwr_txt = open("/tmp/mika_ch_power.txt").read().strip() if os.path.exists("/tmp/mika_ch_power.txt") else "PWR:--"
    doy_hud = now_dt.timetuple().tm_yday
    sid_hud = (((sec_day / 86400.0) * 360.0) + ((doy_hud / 365.25) * 360.0)) % 360.0
    tilt_hud = -23.44 * math.cos((2.0 * math.pi * (doy_hud - 80)) / 365.25)
    
    lat_r, decl_r = math.radians(float(_sec['MIKA_LAT'])), math.radians(tilt_hud)
    ha_r = math.radians(((sec_day / 86400.0) * 360.0) - 180.0)
    sun_elev = math.degrees(math.asin(max(-1.0, min(1.0, math.sin(lat_r)*math.sin(decl_r) + math.cos(lat_r)*math.cos(decl_r)*math.cos(ha_r)))))
    moon_dist = int(384400 - 20600 * math.cos(moon_ang))
    
    try:
        load_1m = os.getloadavg()[0]
        mem_info = open("/proc/meminfo").read()
        m_tot = int(re.search(r"MemTotal:\s+(\d+)", mem_info).group(1)) // 1024
        m_av = int(re.search(r"MemAvailable:\s+(\d+)", mem_info).group(1)) // 1024
        ram_pct = int(((m_tot - m_av) / max(1, m_tot)) * 100)
        gpu_txt = ""
        if not os.path.exists("/tmp/mika_gpu.txt") or time.time() - os.path.getmtime("/tmp/mika_gpu.txt") > 3:
            try:
                g_out = subprocess.check_output(["nvidia-smi", "--query-gpu=temperature.gpu,power.draw", "--format=csv,noheader,nounits"], timeout=1).decode().strip().split(",")
                open("/tmp/mika_gpu.txt", "w").write(f" | GPU {g_out[0].strip()}°C {float(g_out[1]):.0f}W")
            except Exception:
                open("/tmp/mika_gpu.txt", "w").write("")
        gpu_txt = open("/tmp/mika_gpu.txt").read().strip()
        ai_fc = open("/tmp/mika_ai_fc.txt").read().strip() if os.path.exists("/tmp/mika_ai_fc.txt") else ""
        sys_str = f"CPU {load_1m:.2f} | RAM {ram_pct}%{gpu_txt}{ai_fc}"
    except Exception:
        sys_str = "System OK"
    
    line1 = f"MIKA KOSMOS  •  {now_dt.strftime('%d.%m.%Y %H:%M:%S')} CET  •  Sternzeit {sid_hud:.1f}°  •  Sonne {sun_elev:+.1f}°  •  Mond {illum:.1f}% ({moon_dist:,} km)".replace(",", ".")
    line2 = f"{_sec['MIKA_CITY']}: {w_txt}  •  {sys_str}  •  {pwr_txt}  •  {ag_txt}  •  {s_txt}"
    
    # Persoenlicher Daten-Schleier (aktiv wenn /tmp/mika_privacy.lock existiert)
    privacy_on = os.path.exists("/tmp/mika_privacy.lock")
    if privacy_on:
        import hashlib
        h_sig = hashlib.sha256(f"{tick}:{now_dt.minute}".encode()).hexdigest()[:12].upper()
        p_info = open("/tmp/mika_active_persona.txt").read().strip().split("|") if os.path.exists("/tmp/mika_active_persona.txt") else ["VEIL-DEFAULT", "UTC", "masked-node"]
        line1 = f"MIKA KOSMOS [{p_info[0]}]  •  {now_dt.strftime('%H:%M:%S')} ({p_info[1]})  •  SIG:{h_sig}  •  Mond {illum:.0f}%"
        line2 = f"HOST: {p_info[2]}  •  {ag_txt}  •  Telemetrie: VERSCHLÜSSELT"
    
    pad = int(10 * sc_f)
    hh = int(36 * sc_f)
    hw = max(d.textbbox((0, 0), line1)[2], d.textbbox((0, 0), line2)[2]) + pad * 2
    hx0, hy1 = int(16 * sc_f), h - int(34 * sc_f)
    hy0, hx1 = hy1 - hh, hx0 + hw
    
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    hd = ImageDraw.Draw(ov)
    hd.rounded_rectangle([hx0, hy0, hx1, hy1], radius=max(4, int(6 * sc_f)), fill=(5, 13, 25, 165), outline=(75, 185, 250, 105), width=1)
    hd.line([(hx0, hy0 + 3), (hx0, hy1 - 3)], fill=(115, 225, 255, 210), width=max(2, int(2 * sc_f)))
    img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    d = ImageDraw.Draw(img)
    d.text((hx0 + pad, hy0 + int(hh * 0.28)), line1, fill=(180, 238, 255), anchor="lm")
    d.text((hx0 + pad, hy0 + int(hh * 0.74)), line2, fill=(120, 210, 248), anchor="lm")
    # Unsichtbare LSB-Steganografie aus ~/.mika_vault.txt (falls vorhanden)
    vault_f = os.path.expanduser("~/.mika_vault.txt")
    if os.path.exists(vault_f):
        msg = (open(vault_f, "rb").read()[:240] + b"\x00")
        bits = np.unpackbits(np.frombuffer(msg, dtype=np.uint8))
        v_arr = np.array(img, dtype=np.uint8)
        flat = v_arr.reshape(-1)
        flat[:len(bits)] = (flat[:len(bits)] & 0xFE) | bits
        img = Image.fromarray(flat.reshape(v_arr.shape), "RGB")
    
    # Handy-Wallpaper (1080x2400 alle 30s)
    if int(time.time()) % 30 == 0:
        mw_h, mh_h = 1080, 2400
        mob = Image.new("RGB", (mw_h, mh_h), (0, 0, 0))
        # Sternenhimmel hochkant einpassen
        bg_m = img.crop((cx - mw_h // 2, 0, cx + mw_h // 2, h)).resize((mw_h, mh_h), Image.LANCZOS)
        mob.paste(bg_m, (0, 0))
        # Zentrale Erde + Atom-Orbitale + Mond mittig im Handy-Display platzieren
        center_crop = img.crop((cx - int(340 * sc_f), cy - int(340 * sc_f), cx + int(340 * sc_f), cy + int(340 * sc_f))).resize((920, 920), Image.LANCZOS)
        mob.paste(ImageChops.screen(mob.crop((80, 720, 1000, 1640)), center_crop), (80, 720))
        # Live-Sonne oben mittig & Sektor-Zoom unten mittig auf dem Smartphone
        if os.path.exists("/tmp/mika_sun.jpg"):
            msun_mob = sun_clean.resize((240, 240), Image.LANCZOS)
            mob.paste(ImageChops.screen(mob.crop((420, 180, 660, 420)), msun_mob), (420, 180))
    
        # Handy-Daten-Schleier & Status-HUD (maskiert bei aktivem mika_veil alle persoenlichen Daten)
        md = ImageDraw.Draw(mob)
        if os.path.exists("/tmp/mika_privacy.lock"):
            import hashlib
            msig = hashlib.sha256(f"MOB:{tick}:{now_dt.minute}".encode()).hexdigest()[:10].upper()
            md.text((540, 2240), f"MIKA MOBILE [VEIL-ACTIVE] • SIG:{msig} • [MASKED]", fill=(120, 225, 255), anchor="mm")
        else:
            md.text((540, 2240), f"MIKA KOSMOS • {now_dt.strftime('%H:%M')} CET • Mond {illum:.0f}%", fill=(140, 220, 255), anchor="mm")
    
        # Metadatenfrei speichern (kein EXIF, kein GPS, keine Software-Tags)
        mob.save("/tmp/mika_mobile_wall.jpg", quality=88, optimize=True)
    
    # Unsichtbarer A/B-Double-Buffer ohne Flackern beim Neuladen
    global _prev_frame, _dizzel_mask
    if _prev_frame is not None and _prev_frame.size == img.size:
        if _dizzel_mask is None:
            yy_d, xx_d = np.mgrid[0:h, 0:w]
            b4 = np.array([[180, 220, 190, 230], [240, 200, 250, 210], [185, 225, 195, 235], [245, 205, 255, 215]], dtype=np.uint8)
            _dizzel_mask = Image.fromarray(b4[yy_d & 3, xx_d & 3], "L")
        # Sanftes Dizzel-Blending (85% neues Frame fein eingewoben in vorheriges Frame)
        blended = Image.composite(img, _prev_frame, _dizzel_mask)
    else:
        blended = img
    _prev_frame = img.copy()

    slot = "A" if int(time.time()) % 2 == 0 else "B"
    live_path = f"/tmp/mika_wall_{slot}.bmp"
    tmp_out = f"/tmp/mika_wall_{slot}_{os.getpid()}.tmp.bmp"
    blended.save(tmp_out, format="BMP")
    os.replace(tmp_out, live_path)
    if int(time.time()) % 60 == 0:
        img.save("/home/nick/mika_v2/mika_clock_wall.png", compress_level=1)
    if os.path.exists("/tmp/mika_gaming.lock"):
        time.sleep(16)
    os.system(f'DISPLAY=:0 gsettings set org.cinnamon.desktop.background picture-uri "file://{live_path}" 2>/dev/null')

if __name__ == "__main__":
    import sys
    if "--bench" in sys.argv:
        import statistics
        for rnd in range(1, 4):
            ts = []
            for _ in range(10):
                t0 = time.perf_counter()
                render_once()
                ts.append((time.perf_counter() - t0) * 1000.0)
            print(f"In-Process Runde {rnd}/3: Schnitt = {statistics.mean(ts):5.1f} ms | Max = {max(ts):5.1f} ms | Jitter = ±{statistics.pstdev(ts):4.1f} ms")
    else:
        while True:
            t0 = time.perf_counter()
            render_once()
            dt = time.perf_counter() - t0
            time.sleep(max(2.0, 15.0 - dt))
