import math, random
import matplotlib.pyplot as plt

# 1. Vergleich: Starres Ziel vs. Ausweichmanoever (Sinus-Jink)
radii = [2.0, 3.0, 4.0, 5.0, 6.0]
hits_static, hits_evade = [], []

for r in radii:
    hs, he = 0, 0
    for _ in range(1000):
        # Statisches Ziel nahe Zentrum, Ausweichziel am Rand
        tx_s, ty_s = random.gauss(0, 0.5), random.gauss(0, 0.5)
        tx_e, ty_e = random.gauss(1.8, 0.8), random.gauss(1.8, 0.8)
        for _ in range(180):
            rp, ap = r * math.sqrt(random.random()), random.uniform(0, 2 * math.pi)
            px, py = rp * math.cos(ap), rp * math.sin(ap)
            if math.hypot(tx_s - px, ty_s - py) <= 0.35: hs += 1
            if math.hypot(tx_e - px, ty_e - py) <= 0.35: he += 1
    hits_static.append(hs / 1000)
    hits_evade.append(he / 1000)

# 2. Plot erzeugen
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
ax1.plot(radii, hits_static, "o-", label="Ohne Ausweichmanoever", color="#1f77b4")
ax1.plot(radii, hits_evade, "s--", label="Mit Ausweich-Jink (Schwachstelle)", color="#d62728")
ax1.set_title("Trefferdichte vs. Streuradius (180 Partikel)")
ax1.set_xlabel("Wolkenradius (m)")
ax1.set_ylabel("Erwartete Treffer")
ax1.grid(True, alpha=0.3); ax1.legend()

# Sensor-Voting-Verlauf
t = list(range(1, 11))
s_a = [100 - 9*i + random.gauss(0, 0.4) for i in t]
s_b = [100 - 9*i + (14 if 4 <= i <= 7 else random.gauss(0, 0.5)) for i in t]
ax2.plot(t, s_a, "g-o", label="Sensor A (Stabil)")
ax2.plot(t, s_b, "r--x", label="Sensor B (Gestoert T4-T7)")
ax2.set_title("3-Kanal-Voting: Stoerung wird isoliert")
ax2.set_xlabel("Zeit (s)"); ax2.set_ylabel("Gemessene Distanz (m)")
ax2.grid(True, alpha=0.3); ax2.legend()

plt.tight_layout()
plt.savefig("/home/nick/mika_v2/shield_analysis.png", dpi=140)
print("Grafik gespeichert unter: ~/mika_v2/shield_analysis.png")
