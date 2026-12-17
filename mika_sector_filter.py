import json, math, urllib.request

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "MIKA-SectorFilter/2.0"})
    return json.loads(urllib.request.urlopen(req, timeout=10).read().decode())

# Stoerfilter: Trennt normale Transponder-Ziele von GPS-Stoerungen / unplausiblen Spruengen
def filter_anomalies(states):
    clean, jammed = [], []
    for s in states:
        lon, lat, vel = s[5], s[6], (s[9] or 0) * 3.6
        if lon is None or lat is None or vel > 1250:
            jammed.append((s[1] or "UNKNOWN").strip())
        else:
            clean.append(s)
    return clean, jammed

SECTORS = {
    "Mitteleuropa (Neuötting-Sektor)": (47.5, 11.5, 49.0, 13.8),
    "Osteuropa-Korridor (Grenzraum)":  (45.0, 22.0, 52.0, 32.0),
}

print("=== MIKA SEKTOR-SCANNER & GPS-STÖRFILTER ===\n")
for name, (lamin, lomin, lamax, lomax) in SECTORS.items():
    url = "https://" + f"opensky-network.org/api/states/all?lamin={lamin}&lomin={lomin}&lamax={lamax}&lomax={lomax}"
    try:
        raw = fetch(url).get("states") or []
        clean, jammed = filter_anomalies(raw)
        print(f"[{name}]")
        print(f"  Rohziele: {len(raw):3d} | Sauber: {len(clean):3d} | Gefilterte Stör-/Ausreißer-Signale: {len(jammed)}")
    except Exception as e:
        print(f"[{name}] Abruf-Limit erreicht ({e})")
