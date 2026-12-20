import datetime, fcntl, json, math, os, sys, time, urllib.request
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_lock = open("/tmp/mika_continuous_radar.lock", "w")
try: fcntl.flock(_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
except IOError: sys.exit(0)

MEM_FILE = "/home/nick/mika_v2/mika_radar_memory.json"
IMG_FILE = "/home/nick/mika_v2/mika_live_radar.png"
LAT0, LON0 = 48.24, 12.68  # Neuötting Zentrum

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "MIKA-Radar/2.0"})
    return json.loads(urllib.request.urlopen(req, timeout=8).read().decode())

def load_mem():
    if os.path.exists(MEM_FILE):
        return json.load(open(MEM_FILE))
    return {"cycles": 0, "avg_flights": 20.0, "avg_quakes_7d": 5.0, "history": []}

def scan_once():
    mem = load_mem()
    mem["cycles"] += 1

    # 1. OpenSky Live-Luftraum (80 km um Neuötting)
    try:
        u_sky = "https://" + "opensky-network.org/api/states/all?lamin=47.5&lomin=11.6&lamax=49.0&lomax=13.7"
        states = fetch_json(u_sky).get("states") or []
    except Exception:
        states = []

    # 2. USGS Krusten- & Mikrobeben-Scan (Alpen/Voralpenraum letzte 7 Tage)
    try:
        t_start = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=7)).strftime("%Y-%m-%d")
        u_eq = "https://" + f"earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&starttime={t_start}&minlatitude=45.5&maxlatitude=49.5&minlongitude=9.0&maxlongitude=15.5"
        quakes = fetch_json(u_eq).get("features") or []
    except Exception:
        quakes = []

    # 3. Selbstlernende Basislinie (Exponentieller Gleitmittelwert -> wird mit jedem Lauf genauer)
    alpha = 0.15
    mem["avg_flights"] = (1 - alpha) * mem["avg_flights"] + alpha * len(states)
    mem["avg_quakes_7d"] = (1 - alpha) * mem["avg_quakes_7d"] + alpha * len(quakes)
    blasts = [q for q in quakes if q["properties"].get("type") in ("explosion", "quarry blast") or (q["geometry"]["coordinates"][2] or 0) <= 1.0]
    tectonic = [q for q in quakes if q not in blasts]
    crust_ratio = len(tectonic) / max(0.5, mem["avg_quakes_7d"])
    crust_status = "ERHÖHT (Spannungstrend)" if crust_ratio > 1.35 else "NORMAL (Stabil)"

    ts = datetime.datetime.now().strftime("%H:%M:%S")
    entry = f"[{ts}] Zyklus #{mem['cycles']} | Ziele: {len(states)} (Basis: {mem['avg_flights']:.1f}) | Kruste 7d: {len(tectonic)} Tektonik / {len(blasts)} Explosionen -> {crust_status}"
    mem["history"] = (mem["history"] + [entry])[-15:]
    json.dump(mem, open(MEM_FILE, "w"), indent=2)
    print(entry)
    try: __import__('mika_tower_learner').learn_from_sky(); __import__('mika_early_warning').evaluate_early_warning()
    except Exception: pass
    if len(tectonic) >= 2 or len(blasts) >= 1 or abs(len(states) - mem["avg_flights"]) > 20:
        os.system(f'DISPLAY=:0 notify-send -u critical "MIKA Radar-Anomalie" "{entry}"')

    # 4. Live-Radar-Bild rendern
    fig, ax = plt.subplots(figsize=(6.5, 6.5), subplot_kw={"projection": "polar"})
    ax.set_theta_zero_location("N"); ax.set_theta_direction(-1)
    for s in states:
        lon, lat = s[5], s[6]
        vel_kmh = (s[9] or 0) * 3.6
        if lon is None or lat is None or vel_kmh > 1250: continue
        dx = (lon - LON0) * 111.3 * math.cos(math.radians(LAT0))
        dy = (lat - LAT0) * 111.3
        dist = math.hypot(dx, dy)
        if dist <= 90:
            ang = math.atan2(dx, dy)
            ax.scatter(ang, dist, color="#00ff88", s=35, zorder=5)
            cs = (s[1] or "").strip()
            if cs: ax.text(ang, dist + 2, cs, fontsize=7, color="#111111")
    ax.set_ylim(0, 90)
    ax.set_title(f"MIKA LIVE-RADAR NEUÖTTING ({ts})\nFlüge: {len(states)} | Kruste: {crust_status} ({len(quakes)}/7d)", fontsize=10)
    plt.tight_layout()
    plt.savefig(IMG_FILE, dpi=130)
    plt.close()

if __name__ == "__main__":
    scan_once()
    if "--daemon" in sys.argv:
        while True:
            time.sleep(180)
            scan_once()
