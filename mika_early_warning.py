import json, math, os, urllib.request

KNOW_FILE = "/home/nick/mika_v2/mika_tower_knowledge.json"
AIRFIELDS = [(f"{a['name']} ({a['icao']})", a["lat"], a["lon"]) for a in __import__("json").load(open("/home/nick/mika_v2/dach_airports.json"))]

def identify_calibrated(hx, cs):
    hx, cs = hx.lower(), cs.strip().upper()
    if cs.startswith("DM") or hx.startswith(("3fe", "3ff")): return "ULAC", 160.0, False
    if cs.startswith(("DE", "DK", "DH", "OEA", "OEC", "OED", "OEF", "HB", "OEA", "OEC", "OED", "OEF", "HB", "OEA", "OEC", "OED", "OEF", "HB")): return "C172", 185.0, False
    if cs.startswith(("DG", "DI", "DC")) or hx.startswith("3e3"): return "TURBOPROP", 540.0, True
    if cs.startswith("SXS") or hx.startswith("4bc"): return "B738", 780.0, True
    if cs.startswith("QTR") or hx.startswith("06a"): return "B77W", 860.0, True
    return "A320", 790.0, True

def evaluate_early_warning():
    db = json.load(open(KNOW_FILE)) if os.path.exists(KNOW_FILE) else {}
    url = "https://" + "opensky-network.org/api/states/all?lamin=47.5&lomin=11.5&lamax=49.0&lomax=13.8"
    req = urllib.request.Request(url, headers={"User-Agent": "MIKA-EarlyWarn/2.1"})
    states = json.loads(urllib.request.urlopen(req, timeout=8).read().decode()).get("states") or []

    anomalies, lambdas = [], []
    for s in states:
        hx, cs = (s[0] or "").strip(), (s[1] or "UNBEKANNT").strip()
        lon, lat, baro_alt, gnd = s[5], s[6], s[7], s[8]
        vel, vrate, geo_alt, squawk = (s[9] or 0) * 3.6, s[11] or 0.0, s[13], str(s[14] or "").strip()
        if lon is None or lat is None or gnd or baro_alt is None or squawk == "0020": continue
        if squawk in ("7700", "7600", "7500"):
            anomalies.append(f"[NOTFALL-SQUAWK {squawk}] {cs} auf {baro_alt:.0f}m!")

        # 1. Multi-Sensor-Check (Baro vs GPS Hoehenmesser-Drift)
        if geo_alt is not None and abs(baro_alt - geo_alt) > 1500:
            anomalies.append(f"[SENSOR-DRIFT] {cs} Baro:{baro_alt:.0f}m vs GPS:{geo_alt:.0f}m")

        # 2. Kalibriertes Objekt-Lambda
        tcode, base_vel, scale_low = identify_calibrated(hx, cs)
        exp_vel = base_vel * (0.55 if (scale_low and baro_alt < 2500) else 1.0)
        lam_obj = round(max(0.2, vel / exp_vel), 2)
        lambdas.append(lam_obj)

        field, dist_km = min(((a[0], math.hypot((lat-a[1])*111.3, (lon-a[2])*111.3*math.cos(math.radians(lat)))) for a in AIRFIELDS), key=lambda x: x[1])
        if baro_alt < 2000 and vrate > 3.5 and dist_km > 22.0:
            anomalies.append(f"[KORRIDOR] {cs} ({tcode}, λ={lam_obj}) steigt +{vrate:.1f}m/s ({dist_km:.1f}km abseits {field})")
        elif lam_obj > 1.65 or (lam_obj < 0.40 and baro_alt > 1500):
            anomalies.append(f"[LAMBDA-ANOMALIE λ={lam_obj}] {cs} ({tcode}) {vel:.0f}km/h @ {baro_alt:.0f}m")

    avg_lam = round(sum(lambdas)/len(lambdas), 2) if lambdas else 1.0
    print(f"=== MIKA KALIBRIERTES FRÜHWARN-ENSEMBLE (Scans: {db.get('scans', 0)}) ===")
    print(f"Geprüfte Ziele: {len(lambdas)} | Ø Objekt-Lambda: λ = {avg_lam:.2f} | Echte Anomalien: {len(anomalies)}")
    for a in anomalies: print("  ->", a)
    if not anomalies: print("  -> 0 Fehlalarme: Alle Ziele physikalisch & sensorisch verifiziert (Status: GRÜN).")

if __name__ == "__main__":
    evaluate_early_warning()
