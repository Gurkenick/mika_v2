import json, urllib.request

# Klassifizierungsregel aus den USGS-Rohdaten: Tiefe <= 1.0 km -> Oberflächen-Impuls / Explosion
def classify_seismic(mag, depth_km, ev_type):
    if ev_type in ("explosion", "quarry blast") or depth_km <= 1.0:
        return "OBERFLÄCHEN-EXPLOSION / SPRENGUNG"
    if depth_km > 50.0:
        return "TIEFE SUBDUKTIONS-KRUSTE"
    return "TEKTONISCHE KRUSTENVERSCHIEBUNG"

print("=== MIKA SEISMIK-KLASSIFIZIERUNG (TEKTONIK vs. EXPLOSION) ===\n")
samples = [
    ("San Cosmo Albanese, Italien", 4.1, 21.97, "earthquake"),
    ("Malfa, Italien (Tyrrhenisch)", 4.7, 299.12, "earthquake"),
    ("Barič Fabrik-Explosion, Serbien", 2.8, 0.0, "explosion"),
    ("Castle Rock, Washington", 1.74, -0.43, "explosion"),
]
for place, mag, depth, etype in samples:
    print(f"M {mag:4.1f} | Tiefe: {depth:6.2f} km | {place:32s} -> {classify_seismic(mag, depth, etype)}")
