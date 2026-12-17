# Open-Source-Referenzprofile (IRIS / USGS / Raspberry Shake Kennwerte)
PROFILES = {
    "SpaceX Starship (Super Heavy)": {"thrust_mn": 74.4, "freq_hz": 12.0, "duration_s": 45.0, "type": "Dauerschub (33x Raptor)"},
    "NASA Saturn V (F-1 Booster)":   {"thrust_mn": 34.5, "freq_hz": 16.5, "duration_s": 50.0, "type": "Dauerschub (5x F-1)"},
    "Impuls-Explosion (Referenz)":   {"thrust_mn": 0.0,  "freq_hz": 4.5,  "duration_s": 0.4,  "type": "N-Welle (Kurzimpuls)"}
}

def classify_event(freq_hz, duration_s):
    best_name, best_score = None, 9999.0
    for name, p in PROFILES.items():
        score = abs(freq_hz - p["freq_hz"]) * 2.0 + abs(duration_s - p["duration_s"]) * 0.5
        if score < best_score:
            best_name, best_score = name, score
    return best_name, PROFILES[best_name]["type"]

print("=== MIKA KLANG- & SEISMIK-KLASSIFIZIERUNG (REFERENZ-PROFILE) ===\n")
tests = [(12.4, 42.0), (16.1, 48.0), (4.8, 0.5)]
for f, d in tests:
    name, etype = classify_event(f, d)
    print(f"Messung: {f:4.1f} Hz | Dauer: {d:4.1f}s -> Erkannt: {name} [{etype}]")
