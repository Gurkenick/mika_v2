import math, random

print("=== MIKA 3-KANAL-VOTING & ADAPTIVE RING-SKALIERUNG ===\n")

# Simulation über 8 Zeitschritte: Sensor B driftet ab T+3 langsam weg (Täuschung/Finte)
true_offset = 0.2
for t in range(1, 9):
    true_offset += 0.38  # Reales Ausweichmanöver wächst stetig bis ~3.2m
    s_optik = true_offset + random.gauss(0, 0.08)
    s_radar = true_offset + (0.45 * (t - 2) if t >= 3 else random.gauss(0, 0.1))  # Langsame Drift!
    # Kanal C: Physikalische Trägheits-Schätzung aus letztem gültigen Trend
    s_inertia = min(4.2, 0.2 + 0.38 * t + random.gauss(0, 0.05))

    # Median-Voting der 3 Kanäle (eliminiert den driftenden Sensor automatisch)
    voted_offset = sorted([s_optik, s_radar, s_inertia])[1]
    ring_outer = max(3.4, voted_offset + 0.8)  # Passt Ring 2 dynamisch an!

    print(f"T+{t}s | Real: {true_offset:.2f}m | Optik: {s_optik:.2f}m | Radar(Drift): {s_radar:.2f}m | Vote: {voted_offset:.2f}m -> Ring-2-Radius: {ring_outer:.2f}m")
