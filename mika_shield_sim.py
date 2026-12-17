import math, random

print("=== MIKA VIRTUELLE SCHUTZSCHILD- & SENSOR-SIMULATION ===\n")

def sim_particle_field(cloud_r, target_r, count, trials=500):
    hits_total = 0
    for _ in range(trials):
        rt, at = cloud_r * math.sqrt(random.random()), random.uniform(0, 2 * math.pi)
        tx, ty = rt * math.cos(at), rt * math.sin(at)
        for _ in range(count):
            rp, ap = cloud_r * math.sqrt(random.random()), random.uniform(0, 2 * math.pi)
            if math.hypot(tx - rp * math.cos(ap), ty - rp * math.sin(ap)) <= target_r:
                hits_total += 1
    return hits_total / trials

def sim_sensor_conflict(noise_a=0.5, noise_b=8.0, steps=5):
    pos = 100.0
    for s in range(1, steps + 1):
        pos -= 15.0
        sa, sb = pos + random.gauss(0, noise_a), pos + random.gauss(0, noise_b)
        diff = abs(sa - sb)
        st = "KONFLIKT -> VOTING AKTIV (Sensor B verworfen)" if diff > 5.0 else "SYNCHRON"
        print(f"  T+{s}s | Real: {pos:5.1f} | Sensor A: {sa:5.1f} | Sensor B: {sb:5.1f} | Diff: {diff:4.1f} -> {st}")

print("[1] SENSOR-FUSION & DISKREPANZ-TEST (KALMAN-VOTING):")
sim_sensor_conflict()

print("\n[2] VIRTUELLE PARTIKEL-STREUWOLKE (MONTE-CARLO):")
for c in range(50, 350, 100):
    print(f"  Wolkenradius 4.0m | Partikel: {c:3d} -> Treffer auf Zielzone: {sim_particle_field(4.0, 0.35, c):4.2f}")

e_kj = 0.5 * 0.1 * (2000 ** 2) / 1000.0
print(f"\n[3] ENERGIE-BILANZ: Kinetischer Impuls = {e_kj:,.0f} kJ ({e_kj/4.184:,.0f} kcal)")
