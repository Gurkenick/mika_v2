import math, random

# 6 zivile Sensor-Drohnen im Dizzel-Gitter (x, y in km, Hoehe z in km)
DRONES = [
    (2.0, 2.0, 0.4), (6.0, 2.5, 0.5), (10.0, 2.0, 0.4),
    (2.5, 8.0, 0.5), (6.5, 8.5, 0.6), (10.0, 7.5, 0.4)
]

# Simuliertes ziviles Ereignis (z.B. Waldbrand-Thermik / Wetterballon / Meteor-Eintritt)
ev_x, ev_y, ev_z = 5.8, 5.2, 1.8

print("=== MIKA ZIVILES SENSOR-DROHNEN-MESH (3D-FRÜHWARNUNG & RELAIS) ===\n")
detections = []
for i, (dx, dy, dz) in enumerate(DRONES, 1):
    dist = math.hypot(math.hypot(ev_x - dx, ev_y - dy), ev_z - dz)
    # Kombinierter Sensor-Score (IR-Sichtlinie + Akustik-Laufzeit)
    t_acoustic = dist / 0.343 + random.gauss(0, 0.03)
    snr_db = max(0.0, 45.0 - 20.0 * math.log10(max(0.5, dist)))
    status = "ERFASST (Relais aktiv)" if snr_db > 25.0 else "STANDBY (Eco)"
    if snr_db > 25.0:
        detections.append((i, dist, t_acoustic))
    print(f"Drohne #{i} ({dx:4.1f}, {dy:4.1f} km, H:{dz:.1f}km) | Distanz: {dist:5.2f} km | SNR: {snr_db:4.1f} dB -> {status}")

print(f"\n[MESH-FUSION] {len(detections)}/6 Drohnen im aktiven 3-Kanal-Verbund -> Frühwarnung an Bodenstation übermittelt.")
