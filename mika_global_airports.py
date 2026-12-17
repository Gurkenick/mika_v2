import csv, json, math

# Laedt alle relevanten Flugplaetze im DACH-/Mitteleuropa-Korridor (Lat 45-55, Lon 5-17) aus OurAirports
airports = []
with open("/home/nick/mika_v2/airports.csv", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        atype = row.get("type", "")
        if atype not in ("large_airport", "medium_airport", "small_airport", "heliport"):
            continue
        lat, lon = float(row["latitude_deg"]), float(row["longitude_deg"])
        if 45.0 <= lat <= 55.0 and 5.0 <= lon <= 17.0:
            airports.append({
                "icao": row.get("ident"), "name": row.get("name"),
                "type": atype, "lat": lat, "lon": lon
            })

json.dump(airports, open("/home/nick/mika_v2/dach_airports.json", "w"))
print(f"=== MIKA GLOBALE FLUGHAFEN-DATENBANK KALIBRIERT ===")
print(f"Gespeicherte Flugplätze im Mitteleuropa-Korridor: {len(airports)}")

# Test: Die 5 naechsten Flugplaetze rund um Neuoetting (48.24 N, 12.68 E)
near = sorted(airports, key=lambda a: math.hypot((a["lat"]-48.24)*111.3, (a["lon"]-12.68)*111.3*0.666))[:5]
for a in near:
    d = math.hypot((a["lat"]-48.24)*111.3, (a["lon"]-12.68)*111.3*0.666)
    print(f"  -> {a['icao']:6s} | {a['name']:32s} [{a['type']:14s}] | Distanz: {d:4.1f} km")
