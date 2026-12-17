import datetime, json, math, urllib.request

MEM_FILE = "/home/nick/mika_v2/mika_radar_memory.json"
t_end = datetime.datetime.now(datetime.timezone.utc)
t_start = t_end - datetime.timedelta(days=365 * 3)  # 3 Jahre historische Altdaten

url = (
    "https://" + "earthquake.usgs.gov/fdsnws/event/1/query?format=geojson"
    f"&starttime={t_start.strftime('%Y-%m-%d')}&endtime={t_end.strftime('%Y-%m-%d')}"
    "&minlatitude=45.5&maxlatitude=49.5&minlongitude=9.0&maxlongitude=15.5&minmagnitude=1.5"
)
req = urllib.request.Request(url, headers={"User-Agent": "MIKA-CrustCalib/2.0"})
features = json.loads(urllib.request.urlopen(req, timeout=12).read().decode()).get("features") or []

mags = [f["properties"]["mag"] for f in features if f["properties"]["mag"] is not None]
weeks = 365 * 3 / 7.0
avg_per_week = len(mags) / weeks

# Gutenberg-Richter b-Wert (Aki-Utsu-Formel: b = log10(e) / (M_mean - M_min))
m_min = min(mags) if mags else 1.5
m_mean = sum(mags) / len(mags) if mags else 2.0
b_val = math.log10(math.e) / max(0.05, (m_mean - m_min))

print("=== MIKA HISTORISCHE KRUSTEN-KALIBRIERUNG (3 JAHRE ALPEN/VORALPEN) ===")
print(f"Ausgewertete Beben (M >= 1.5): {len(mags)} in 3 Jahren")
print(f"Kalibrierte Wochen-Basislinie: {avg_per_week:.2f} Events / 7 Tage")
print(f"Stärkstes Ereignis im Zeitraum: M {max(mags) if mags else 0:.1f}")
print(f"Gutenberg-Richter b-Wert:       {b_val:.2f} (Normalbereich: ~0.8 - 1.2)\n")

# In MIKAs Radar-Gedaechtnis speichern
mem = json.load(open(MEM_FILE)) if __import__("os").path.exists(MEM_FILE) else {"cycles": 0, "avg_flights": 25.0, "history": []}
mem["avg_quakes_7d"] = round(avg_per_week, 2)
mem["b_value_baseline"] = round(b_val, 2)
mem["historical_events_3y"] = len(mags)
json.dump(mem, open(MEM_FILE, "w"), indent=2)
print("Gedächtnis (mika_radar_memory.json) erfolgreich mit 3-Jahres-Altdaten kalibriert!")
