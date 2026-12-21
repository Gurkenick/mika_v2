from mika_lambda_sensor import compute_lambda_telemetry
from mika_aircraft_tech import identify_aircraft
from mika_fdr_reference import match_fdr_phase
import datetime, json, math, os, urllib.request

KNOW_FILE = "/home/nick/mika_v2/mika_tower_knowledge.json"
AIRFIELDS = [
    ("München (EDDM)", 48.3538, 11.7861), ("Salzburg (LOWS)", 47.7933, 13.0043),
    ("Mühldorf (EDMY)", 48.2797, 12.5025), ("Eggenfelden (EDME)", 48.3961, 12.7236),
    ("Ampfing (EDNA)", 48.2683, 12.4044)
]

def learn_from_sky():
    db = json.load(open(KNOW_FILE)) if os.path.exists(KNOW_FILE) else {"scans": 0, "learned_starts": {}, "engine_counts": {"TURBOFAN": 0, "KOLBENMOTOR": 0, "ROTOR": 0}}
    url = "https://" + "opensky-network.org/api/states/all?lamin=47.5&lomin=11.5&lamax=49.0&lomax=13.8"
    req = urllib.request.Request(url, headers={"User-Agent": "MIKA-Learner/2.0"})
    states = json.loads(urllib.request.urlopen(req, timeout=8).read().decode()).get("states") or []
    db["scans"] += 1

    for s in states:
        hx, cs = (s[0] or "").strip(), (s[1] or "").strip()
        tcode, spec = identify_aircraft(hx, cs)
        db.setdefault("aircraft_models", {})[tcode] = db.get("aircraft_models", {}).get(tcode, 0) + 1
        lon, lat, alt, gnd = s[5], s[6], s[7] or 0, s[8]
        vel, vrate = (s[9] or 0) * 3.6, s[11] or 0.0
        if lon is None or lat is None or vel > 1250 or gnd:
            continue
        # Triebwerkstyp bestimmen & lernen
        if vel < 160 and alt < 2500: etype = "ROTOR"
        elif vel > 350 or alt > 4500: etype = "TURBOFAN"
        else: etype = "KOLBENMOTOR"
        db["engine_counts"][etype] = db["engine_counts"].get(etype, 0) + 1
        phase, n1 = match_fdr_phase(alt, vel, vrate)
        db.setdefault("fdr_phases", {})[phase] = db.get("fdr_phases", {}).get(phase, 0) + 1
        lam, mix, egt, ir = compute_lambda_telemetry(etype, phase, n1)
        db["last_lambda"] = {"engine": etype, "phase": phase, "lambda": lam, "egt_c": egt, "ir_um": ir}

        # Start-Verifizierung & Flugplatz-Lernkurve
        if alt < 4500 and vrate > 2.5 and cs:
            field = min(AIRFIELDS, key=lambda a: math.hypot((lat-a[1])*111.3, (lon-a[2])*111.3*math.cos(math.radians(lat))))[0]
            prev = db["learned_starts"].get(field, {"count": 0, "avg_vrate": vrate})
            n = prev["count"] + 1
            db["learned_starts"][field] = {"count": n, "avg_vrate": round((prev["avg_vrate"]*prev["count"] + vrate)/n, 2), "last_cs": cs}

    json.dump(db, open(KNOW_FILE, "w"), indent=2)
    print(f"=== MIKA TOWER-WISSENSBASIS (Scan #{db['scans']}) ===")
    print("Erkannte Triebwerks-Signaturen gesamt:", db["engine_counts"])
    print("Gelernte Start-Profile je Flugplatz:   ", db["learned_starts"])

if __name__ == "__main__":
    learn_from_sky()
