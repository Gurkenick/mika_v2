import math, random

# 4 verteilte Smartphone-Knoten (x, y in km)
NODES = [(0.0, 0.0), (12.0, 0.0), (0.0, 12.0), (12.0, 12.0)]
V_SEISMO = 4.5   # km/s (Bodenwelle)
V_AIR    = 0.343 # km/s (Luftschall)

# Simuliertes Ereignis bei (4.2 km, 7.8 km) mit charakteristischer Frequenz-Signatur (z.B. 85 Hz)
true_x, true_y = 4.2, 7.8
sig_hz = 85.0

print("=== MIKA SEISMO-AKUSTISCHES FRÜHWARN-NETZWERK (4 HANDY-KNOTEN) ===\n")
for i, (nx, ny) in enumerate(NODES, 1):
    dist = math.hypot(true_x - nx, true_y - ny)
    t_seismo = dist / V_SEISMO + random.gauss(0, 0.02)
    t_air    = dist / V_AIR + random.gauss(0, 0.05)
    lead_time = t_air - t_seismo
    # Akustischer Fingerabdruck-Check (FFT-Peak-Vergleich)
    detected_hz = sig_hz + random.gauss(0, 0.8)
    match = "SIGNATUR BESTÄTIGT" if abs(detected_hz - sig_hz) < 3.0 else "STÖRGERÄUSCH"
    print(f"Knoten {i} ({nx:4.1f}, {ny:4.1f} km) | Distanz: {dist:5.2f} km | Boden: {t_seismo:5.2f}s | Luft: {t_air:5.2f}s (Vorsprung: +{lead_time:4.1f}s) | {detected_hz:4.1f} Hz -> {match}")

# Triangulation (Grid-Search ueber die gemessenen Boden-Laufzeiten)
meas_t = [math.hypot(true_x - nx, true_y - ny) / V_SEISMO for nx, ny in NODES]
best_err, est_x, est_y = 999.0, 0.0, 0.0
for gx in [x * 0.1 for x in range(121)]:
    for gy in [y * 0.1 for y in range(121)]:
        err = sum((math.hypot(gx - nx, gy - ny) / V_SEISMO - mt) ** 2 for (nx, ny), mt in zip(NODES, meas_t))
        if err < best_err:
            best_err, est_x, est_y = err, gx, gy

print(f"\n[ORTUNG] Realer Ursprung: ({true_x:.1f}, {true_y:.1f} km) -> Trianguliert: ({est_x:.1f}, {est_y:.1f} km)")
