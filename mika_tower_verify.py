import json, math, urllib.request

# Bekannte Flugplaetze im Tower-Sektor rund um Neuoetting (Lat, Lon)
AIRFIELDS = [
    ("München (EDDM)",     48.3538, 11.7861),
    ("Salzburg (LOWS)",    47.7933, 13.0043),
    ("Mühldorf (EDMY)",    48.2797, 12.5025),
    ("Eggenfelden (EDME)", 48.3961, 12.7236),
    ("Ampfing (EDNA)",     48.2683, 12.4044),
]

def nearest_airfield(lat, lon):
    best_name, best_km = "Unbekannt", 9999.0
    for name, alat, alon in AIRFIELDS:
        d = math.hypot((lat - alat) * 111.3, (lon - alon) * 111.3 * math.cos(math.radians(lat)))
        if d < best_km:
            best_name, best_km = name, d
    return best_name, best_km

def classify_climb(vrate, vel_kmh, alt_m):
    if vel_kmh < 180 and abs(vrate) > 1.5:
        return "HUBSCHRAUBER / ROTOR"
    if vrate > 10.0 and vel_kmh > 350:
        return "TURBOFAN / JET-START"
    if vrate > 2.0 and vel_kmh <= 350:
        return "KOLBENMOTOR / PROPELLER-START"
    return "REISEFLUG / SINKFLUG"

url = "https://" + "opensky-network.org/api/states/all?lamin=47.5&lomin=11.5&lamax=49.0&lomax=13.8"
req = urllib.request.Request(url, headers={"User-Agent": "MIKA-Tower/2.0"})
states = json.loads(urllib.request.urlopen(req, timeout=8).read().decode()).get("states") or []

print("=== MIKA TOWER-VERIFIZIERUNG: AKTIVE STARTS & TRIEBWERKSBESTIMMUNG ===\n")
active_takeoffs = 0
for s in states:
    cs = (s[1] or "N/A").strip()
    lon, lat, alt, on_gnd = s[5], s[6], s[7] or 0, s[8]
    vel_kmh, vrate = (s[9] or 0) * 3.6, s[11] or 0.0
    if lon is None or lat is None or vel_kmh > 1250:
        continue
    if not on_gnd and alt < 4500 and vrate > 2.0:
        active_takeoffs += 1
        field, dist_km = nearest_airfield(lat, lon)
        engine = classify_climb(vrate, vel_kmh, alt)
        print(f"[START VERIFIZIERT] {cs:8s} | Höhe: {alt:5.0f}m | Steigrate: +{vrate:4.1f} m/s | {vel_kmh:4.0f} km/h")
        print(f"                    -> Triebwerk: {engine:28s} | Startsektor: {field} ({dist_km:.1f} km)\n")

if active_takeoffs == 0:
    print("Aktuell kein aktiver Steigflug unter 4.500m im Sektor (nur Reiseflug/Boden).")
print(f"Gesamte aktive Transponder-Ziele im Tower-Radius: {len(states)}")
