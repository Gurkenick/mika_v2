import math, random
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Stick-Slip-Simulation (Feder-Masse-Viskositaets-Modell der Erdkruste im Zeitraffer)
steps = 600
stress_high_visc, stress_low_visc = [], []
s_high, s_low = 0.2, 0.2

for t in range(steps):
    # Zähes Medium (hohe Haftreibung -> baut grosse Spannung auf bis zum Bruch)
    s_high += 0.018 + random.gauss(0, 0.002)
    if s_high >= 1.0:
        s_high = 0.15 + random.uniform(0, 0.1)  # Hauptbeben-Entladung!
    stress_high_visc.append(s_high)

    # Dünnflüssigeres Medium (gleitet frueher ab -> viele kleine Mikrobeben)
    s_low += 0.022 + random.gauss(0, 0.003)
    if s_low >= 0.42:
        s_low = 0.18 + random.uniform(0, 0.05)
    stress_low_visc.append(s_low)

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 5.5), sharex=True)
ax1.plot(stress_high_visc, color="#d62728", lw=1.4, label="Zähe Kruste (Hohe Haftreibung -> Seltene, starke Beben)")
ax1.axhline(1.0, color="black", ls="--", alpha=0.5, label="Bruchgrenze (Gesteinsfestigkeit)")
ax1.set_title("MIKA Tektonik-Zeitraffer: Stick-Slip-Spannungsaufbau & Entladung")
ax1.set_ylabel("Krustenspannung (rel.)")
ax1.grid(True, alpha=0.3); ax1.legend(loc="upper right", fontsize=8)

ax2.plot(stress_low_visc, color="#1f77b4", lw=1.2, label="Niedrige Viskosität (Ständiges Abgleiten -> Viele Mikrobeben)")
ax2.axhline(0.42, color="gray", ls="--", alpha=0.5, label="Gleit-Schwelle")
ax2.set_xlabel("Zeitraffer-Schritte (Skalierte Epochen)")
ax2.set_ylabel("Spannung (rel.)")
ax2.grid(True, alpha=0.3); ax2.legend(loc="upper right", fontsize=8)

plt.tight_layout()
out = "/home/nick/mika_v2/mika_crust_timelapse.png"
plt.savefig(out, dpi=140)
print(f"Zeitraffer-Grafik erstellt: {out}")
