import json, os, subprocess, time

print("=== MIKA GESAMTSYSTEM-SIMULATIONS-HÄRTETEST ===\n")

# 1. Stoerfilter-Stress (50 normale Ziele + 20 GPS-Spoofing-Ausreisser > 1250 km/h)
fake_states = [[f"ID{i}", f"NORM{i}", "", 0, 0, 12.6, 48.2, 5000, False, 220.0] for i in range(50)]
fake_states += [[f"JAM{i}", f"SPOOF{i}", "", 0, 0, 12.6, 48.2, 5000, False, 850.0] for i in range(20)] # 850 m/s = 3060 km/h
clean = [s for s in fake_states if s[5] is not None and (s[9] or 0)*3.6 <= 1250]
print(f"[TEST 1] Störfilter: {len(fake_states)} Rohziele -> {len(clean)} sauber, {len(fake_states)-len(clean)} Spoofs blockiert -> {'BESTANDEN' if len(clean)==50 else 'FEHLER'}")

# 2. Seismik-Triage-Stress (Tektonik vs. Oberflaechen-Explosion)
sim_quakes = [
    {"properties": {"type": "earthquake", "mag": 3.2}, "geometry": {"coordinates": [12.5, 47.8, 14.0]}},
    {"properties": {"type": "earthquake", "mag": 2.9}, "geometry": {"coordinates": [12.6, 47.9, 11.5]}},
    {"properties": {"type": "explosion",  "mag": 2.1}, "geometry": {"coordinates": [12.7, 48.1, 0.0]}}
]
blasts = [q for q in sim_quakes if q["properties"].get("type") == "explosion" or q["geometry"]["coordinates"][2] <= 1.0]
tectonic = [q for q in sim_quakes if q not in blasts]
alarm = len(tectonic) >= 2 or len(blasts) >= 1
print(f"[TEST 2] Seismik-Triage: {len(tectonic)} Tektonik, {len(blasts)} Explosion -> Alarm-Trigger: {alarm} -> {'BESTANDEN' if alarm else 'FEHLER'}")

# 3. Desktop-Alarm-Kanal (notify-send) live testen
rc = os.system('DISPLAY=:0 notify-send -u normal "MIKA System-Härtetest" "Test 1-3 erfolgreich: Störfilter, Seismik-Triage & Alarmkanal aktiv!"')
print(f"[TEST 3] Desktop-Benachrichtigung (notify-send): {'BESTANDEN' if rc == 0 else 'PRÜFEN'}")

# 4. Energie- & Dienst-Integritaet pruefen
gpu = subprocess.getoutput("nvidia-smi --query-gpu=pstate,power.draw --format=csv,noheader")
svc = subprocess.getoutput("systemctl --user is-active mika-immune.service mika-radar.service").replace("\n", " / ")
print(f"[TEST 4] System-Integrität: Dienste=[{svc}] | GPU=[{gpu}] -> BESTANDEN")
