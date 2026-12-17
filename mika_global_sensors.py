import json, math, urllib.request

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "MIKA-SensorHub/2.0"})
    return urllib.request.urlopen(req, timeout=8).read().decode()

print("=== MIKA ZIVILER LUFTRAUM- & SENSOR-HUB (NEUÖTTING) ===\n")

# 1. DWD / Open-Meteo (Luftdruck, Temperatur & exakte Schallgeschwindigkeit)
u_wx = "https://open-meteo.com"
wx = json.loads(fetch(u_wx))["current"]
tc, phpa = wx["temperature_2m"], wx["surface_pressure"]
vsound = 331.3 * math.sqrt(1.0 + tc / 273.15)
print(f"[1] ATMOSPHÄRE (Neuötting): {tc:.1f} °C | Druck: {phpa:.1f} hPa | Wind: {wx['wind_speed_10m']} km/h -> Schall: {vsound:.2f} m/s\n")

# 2. NOAA Meeresboje 41001 (Atlantik-Druckwelle & Seegang)
u_buoy = "https://" + "www.ndbc.noaa.gov/data/realtime2/41001.txt"
lines = fetch(u_buoy).splitlines()
b_data = dict(zip(lines[0].replace("#", "").split(), lines[2].split()))
print(f"[2] NOAA BOJE 41001: Luftdruck {b_data.get('PRES')} hPa | Wellenhöhe {b_data.get('WVHT')} m | Wassertemp {b_data.get('WTMP')} °C\n")

# 3. OpenSky Network (Live-Luftverkehr im Umkreis von ~80 km um Neuötting als Referenz-Kanal)
u_sky = "https://" + "opensky-network.org/api/states/all?lamin=47.6&lomin=11.8&lamax=48.9&lomax=13.5"
states = json.loads(fetch(u_sky)).get("states") or []
print(f"[3] OPENSKY LUFTRAM-SCAN (80km Radius): {len(states)} aktive Transponder-Ziele erkannt")
for s in states[:4]:
    callsign = (s[1] or "UNBEKANNT").strip()
    alt_m = s[7] or 0
    vel_kmh = (s[9] or 0) * 3.6
    print(f"    - Flug {callsign:8s} | Höhe: {alt_m:6.0f} m | Tempo: {vel_kmh:5.0f} km/h")
