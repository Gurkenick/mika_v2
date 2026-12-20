import urllib.request, json, os, time
from datetime import datetime, timezone, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed
from PIL import Image, ImageFilter

def load_mika_secret():
    cfg = {"MIKA_CITY": "SECTOR-48N", "MIKA_LAT": "48.24", "MIKA_LON": "12.68"}
    sf = os.path.expanduser("~/.mika_secret.env")
    if os.path.exists(sf):
        for ln in open(sf):
            if "=" in ln and not ln.strip().startswith("#"):
                k, v = ln.strip().split("=", 1)
                cfg[k.strip()] = v.strip().strip('"').strip("'")
    return cfg

_sec = load_mika_secret()
status_file = "/tmp/mika_status.txt"
lock_file = "/tmp/mika_worker.lock"

def set_status(pct, label, start_t):
    elapsed = time.time() - start_t
    eta_str = f"~{int((elapsed / pct) * (100 - pct))}s" if (pct > 5 and pct < 100) else ("Fertig" if pct >= 100 else "...")
    with open(status_file, "w") as f:
        f.write(f"Sync: {pct}% ({label} | ETA: {eta_str})")

if os.path.exists(lock_file) and time.time() - os.path.getmtime(lock_file) < 300:
    exit(0)

open(lock_file, "w").close()
if os.path.exists("/tmp/mika_gaming.lock"):
    exit(0)  # Spiel laeuft -> 100% Netzwerk-Funkstille, 0 Bytes Internetlast

t0 = time.time()

try:
    set_status(5, "Wetter & Sonne", t0)
    try:
        u = (
            "https://api.open-meteo."
            + "com/v1/forecast?latitude={_sec['MIKA_LAT']}&longitude={_sec['MIKA_LON']}"
            + "&current=temperature_2m,apparent_temperature,cloud_cover,wind_speed_10m,pressure_msl"
        )
        c = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"Accept-Encoding": "gzip"}), timeout=4).read())["current"]
        with open("/tmp/mika_weather.txt", "w") as f:
            f.write(
                f"{c['temperature_2m']}°C (gef. {c['apparent_temperature']}°C) | "
                f"Wolken: {c['cloud_cover']}% | Wind: {c['wind_speed_10m']} km/h | {int(c['pressure_msl'])} hPa"
            )
    except Exception:
        pass

    try:
        su = "https://sdo.gsfc." + "nasa.gov/assets/img/latest/latest_1024_0171.jpg"
        urllib.request.urlopen(su, timeout=4)
    except Exception:
        pass

        # FourCastNet-v2 KI-Prognose (+24h) einbinden, falls GRIB-Datei bereitsteht
    grib_p = os.path.expanduser("~/fourcastnetv2-small.grib")
    if os.path.exists(grib_p) and os.path.getsize(grib_p) > 100000:
        try:
            import subprocess
            cmd = [os.path.expanduser("~/mika_ai_venv/bin/python3"), "-c",
                   f"import earthkit.data as e; ds=e.from_source('file','{grib_p}').sel(param='2t').to_xarray(); "
                   f"v=float(ds['2t'].sel(latitude={_sec['MIKA_LAT']},longitude={_sec['MIKA_LON']},method='nearest').isel(step=-1))-273.15; print(f'{{v:.1f}}')"]
            ai_t = subprocess.check_output(cmd, timeout=8).decode().strip()
            with open("/tmp/mika_ai_fc.txt", "w") as af:
                af.write(f" | KI+24h: {ai_t}°C")
        except Exception:
            pass

    set_status(15, "NASA 4K 0/32", t0)
    now_utc = datetime.now(timezone.utc)
    d = (now_utc - timedelta(days=1) if now_utc.hour < 14 else now_utc).strftime("%Y-%m-%d")
    base = "https://gibs.earthdata." + "nasa.gov/wmts/epsg4326/best/MODIS_Terra_CorrectedReflectance_TrueColor/default/"

    def get_t(rc):
        r, col = rc
        url = f"{base}{d}/250m/3/{r}/{col}.jpg"
        tmp = f"/tmp/mika_t_{r}_{col}.jpg"
        try:
            urllib.request.urlretrieve(url, tmp)
            im = Image.open(tmp).convert("RGB")
            os.remove(tmp)
            return (r, col, im)
        except Exception:
            return (r, col, None)

    tasks = [(r, col) for r in range(4) for col in range(8)]
    results = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        futures = {ex.submit(get_t, rc): rc for rc in tasks}
        done = 0
        for fut in as_completed(futures):
            results.append(fut.result())
            done += 1
            set_status(15 + int((done / 32) * 75), f"Kacheln {done}/32", t0)

    set_status(92, "4K Stitching", t0)
    if any(im is not None for _, _, im in results):
        m = Image.new("RGB", (4096, 2048), (0, 0, 0))
        for r, col, im in results:
            if im is not None:
                m.paste(im, (col * 512, r * 512))
        m.filter(ImageFilter.UnsharpMask(1.2, 120, 3)).save("/tmp/mika_clouds.png", optimize=True)

    set_status(100, "Bereit", t0)
finally:
    if os.path.exists(lock_file):
        os.remove(lock_file)
