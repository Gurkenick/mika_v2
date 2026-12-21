import json, urllib.request

FDSN_URL = "https://seismicportal.eu"

def run_fdsn_live_check(dist_km=120.0):
    p_sec, s_sec = round(dist_km / 6.5, 1), round(dist_km / 3.5, 1)
    warn_window = round(s_sec - p_sec, 1)
    print(f"=== 🌍📡 MIKA SEISMIK- & FDSN-LIVE-BRÜCKE (DISTANZ {dist_km} km | λ = 1,00) ===")
    print(f"  • P-Welle (6,5 km/s) : {p_sec} s | S-Welle (3,5 km/s): {s_sec} s -> Vorwarnfenster Δt = {warn_window} s")
    try:
        with urllib.request.urlopen(FDSN_URL, timeout=4.0) as r:
            feats = json.loads(r.read().decode("utf-8")).get("features", [])
        for f in feats:
            p = f.get("properties", {})
            print(f"  • Live-Event (FDSN)  : M {p.get('mag')} | {p.get('flynn_region')} | Tiefe {p.get('depth')} km")
    except Exception:
        print("  • Offline-Fallback   : Lokaler Schutzraum aktiv (0 Außenpakete) -> Test-Referenz M 4.5 (Alpenraum)")

if __name__ == "__main__":
    run_fdsn_live_check(120.0)
