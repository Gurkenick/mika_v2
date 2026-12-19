import math, os, subprocess, threading, time
import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, GdkPixbuf, GLib

IMG_WALL = os.path.expanduser("~/mika_v2/.mika_orb_wall.ppm")
IMG_ICON = os.path.expanduser("~/mika_v2/.mika_tray_orb.ppm")

def get_cell_state():
    soc, mv, charging = 80, 3980, True
    try:
        raw = subprocess.check_output(["adb", "shell", "dumpsys", "battery"], stderr=subprocess.DEVNULL, encoding="utf-8", timeout=0.8)
        vals = dict((k.strip(), v.strip()) for l in raw.splitlines() if ":" in l for k, v in [l.split(":", 1)])
        soc = int(vals.get("level", 80))
        mv = int(vals.get("voltage", 3980))
        charging = any(vals.get(k) == "true" for k in ("AC powered", "USB powered", "Wireless powered"))
    except Exception:
        pass
    return soc, mv, charging

def mix_rgb(factor):
    f = max(0.0, min(1.0, factor))
    return int(255*(1-f) + 41*f), int(59*(1-f) + 151*f), int(48*(1-f) + 255*f)

def render_ppm_orb(path, size, soc, phase, small_icon=False):
    cx = cy = size // 2
    s = math.sin(phase)
    pulse = (s + 1.0) * 0.5
    full_warm = soc >= 85
    base_r = (size * 0.34) if small_icon else (size * (0.14 + 0.14 * (soc / 100.0)))
    r_orb = max(4.0, base_r + s * (size * (0.07 if small_icon else 0.015)))
    fill_frac = 1.0 if full_warm else (soc / 100.0)

    if full_warm:
        cr, cg, cb = 255, int(140 + pulse * 50), int(40 + pulse * 35)
    else:
        cr, cg, cb = mix_rgb(fill_frac * 0.75 + pulse * 0.25)

    buf = bytearray(size * size * 3)
    water_y = (cy + r_orb) - (fill_frac * r_orb * 2.0)

    for y in range(size):
        dy = y - cy
        row = y * size * 3
        for x in range(size):
            dx = x - cx
            dist = math.hypot(dx, dy)
            idx = row + x * 3
            if dist <= r_orb:
                wave = math.sin((dx / max(1.0, r_orb)) * 3.0 + phase * 1.8) * (1.2 if small_icon else 3.0)
                if y >= water_y + wave:
                    shade = max(0.35, 1.0 - (dist / (r_orb * 1.25)))
                    buf[idx], buf[idx+1], buf[idx+2] = int(cr*shade), int(cg*shade), int(cb*shade)
                else:
                    buf[idx], buf[idx+1], buf[idx+2] = 14, 22, 36
            elif not small_icon:
                ring = abs((dist - r_orb) - ((phase * 18.0) % (size * 0.28)))
                if ring < 2.2 and dist < size * 0.44:
                    fade = max(0.0, 1.0 - dist / (size * 0.44)) * 0.45
                    buf[idx], buf[idx+1], buf[idx+2] = int(cr*fade), int(cg*fade), int(cb*fade)

    with open(path, "wb") as f:
        f.write(f"P6\n{size} {size}\n255\n".encode("ascii"))
        f.write(buf)

def desktop_wallpaper_loop():
    phase = 0.0
    while True:
        soc, mv, _ = get_cell_state()
        render_ppm_orb(IMG_WALL, 360, soc, phase, small_icon=False)
        uri = f"file://{IMG_WALL}"
        subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background", "picture-uri", uri], stderr=subprocess.DEVNULL)
        subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background", "picture-options", "centered"], stderr=subprocess.DEVNULL)
        subprocess.run(["gsettings", "set", "org.cinnamon.desktop.background", "primary-color", "#000000"], stderr=subprocess.DEVNULL)
        phase += 0.55
        time.sleep(6.0)

class MikaTrayOrb:
    def __init__(self):
        self.icon = Gtk.StatusIcon()
        self.icon.set_visible(True)
        self.icon.connect("activate", lambda *_: subprocess.Popen(["xdg-open", "http://127.0.0.1:8768"]))
        self.phase = 0.0
        GLib.timeout_add(350, self.tick)

    def tick(self):
        soc, mv, charging = get_cell_state()
        cell_slope = max(0.25, min(1.8, abs(4150 - mv) / 400.0))
        self.phase += 0.28 * cell_slope
        render_ppm_orb(IMG_ICON, 24, soc, self.phase, small_icon=True)
        pb = GdkPixbuf.Pixbuf.new_from_file(IMG_ICON)
        self.icon.set_from_pixbuf(pb)
        self.icon.set_tooltip_text(f"MIKA Zell-Kugel: {soc}% | {mv} mV (Klick für Live-Orb)")
        return True

if __name__ == "__main__":
    threading.Thread(target=desktop_wallpaper_loop, daemon=True).start()
    MikaTrayOrb()
    Gtk.main()
