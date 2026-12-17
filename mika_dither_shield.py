import math, random
import matplotlib.pyplot as plt

def run_sim(evade_strength, trials=2000):
    hits_single, hits_dither = 0, 0
    for _ in range(trials):
        # Ausweichbewegung des Objekts (seitlicher Versatz)
        angle = random.uniform(0, 2 * math.pi)
        offset = random.gauss(evade_strength, 0.4)
        tx, ty = offset * math.cos(angle), offset * math.sin(angle)

        # Strategie A: 1 grosse Wolke (200 Partikel, Radius 4.2m)
        for _ in range(200):
            rp, ap = 4.2 * math.sqrt(random.random()), random.uniform(0, 2 * math.pi)
            if math.hypot(tx - rp * math.cos(ap), ty - rp * math.sin(ap)) <= 0.35:
                hits_single += 1

        # Strategie B: Gestaffelte Doppel-Wolke (Dizzel-Muster: 100 Zentrum + 100 Ausweichring)
        for _ in range(100):  # Wolke 1: Dichter Kern (0 - 1.8m)
            rp, ap = 1.8 * math.sqrt(random.random()), random.uniform(0, 2 * math.pi)
            if math.hypot(tx - rp * math.cos(ap), ty - rp * math.sin(ap)) <= 0.35:
                hits_dither += 1
        for _ in range(100):  # Wolke 2: Zeitversetzter Ausweichring (1.6m - 3.4m)
            rp = math.sqrt(random.uniform(1.6**2, 3.4**2))
            ap = random.uniform(0, 2 * math.pi)
            if math.hypot(tx - rp * math.cos(ap), ty - rp * math.sin(ap)) <= 0.35:
                hits_dither += 1

    return hits_single / trials, hits_dither / trials

evades = [0.0, 0.8, 1.6, 2.4, 3.2]
res_s, res_d = zip(*[run_sim(e) for e in evades])

for e, s, d in zip(evades, res_s, res_d):
    print(f"Ausweich-Versatz {e:.1f}m | Einzelwolke (200): {s:.2f} Treffer | Dizzel-Doppelwolke (100+100): {d:.2f} Treffer")

plt.figure(figsize=(8, 4.5))
plt.plot(evades, res_s, "s--", label="Einzelne Grosswolke (200 Partikel, R=4.2m)", color="#888888")
plt.plot(evades, res_d, "o-", label="Dizzel-Doppelwolke (100 Kern + 100 Ring)", color="#2ca02c", linewidth=2)
plt.title("MIKA Dizzel-Schutzschild vs. Ausweichmanoever (je 200 Partikel)")
plt.xlabel("Seitlicher Ausweich-Versatz des Objekts (m)")
plt.ylabel("Durchschnittliche Treffer auf Zielzone")
plt.grid(True, alpha=0.3); plt.legend()
plt.tight_layout()
plt.savefig("/home/nick/mika_v2/dither_shield_test.png", dpi=140)
print("Grafik gespeichert: ~/mika_v2/dither_shield_test.png")
