import math, random
import matplotlib.pyplot as plt

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

# 1. Linker Plot: 4-Knoten-Ortungskarte & Wellenkreise (bei t = 2.0s)
nodes = [(0.0, 0.0), (12.0, 0.0), (0.0, 12.0), (12.0, 12.0)]
tx, ty = 4.2, 7.8

for i, (nx, ny) in enumerate(nodes, 1):
    ax1.scatter(nx, ny, color="#1f77b4", s=90, zorder=5)
    ax1.text(nx + 0.3, ny + 0.3, f"Knoten {i}", fontsize=9, fontweight="bold")
    ax1.plot([nx, tx], [ny, ty], ":", color="gray", alpha=0.6)

# Wellenfronten nach t = 2.0 Sekunden
c_seismo = plt.Circle((tx, ty), 4.5 * 2.0, color="#1f77b4", fill=False, lw=2, label="Bodenwelle t=2s (9.0 km)")
c_air = plt.Circle((tx, ty), 0.343 * 2.0, color="#ff7f0e", fill=True, alpha=0.4, label="Luftschall t=2s (0.69 km)")
ax1.add_patch(c_seismo); ax1.add_patch(c_air)
ax1.scatter(tx, ty, color="red", marker="*", s=180, zorder=6, label="Triangulierter Ursprung (4.2, 7.8 km)")
ax1.set_xlim(-1, 13.5); ax1.set_ylim(-1, 13.5)
ax1.set_title("Seismo-Akustische Triangulation & Zeitvorsprung")
ax1.set_xlabel("Ost-West (km)"); ax1.set_ylabel("Nord-Süd (km)")
ax1.grid(True, alpha=0.3); ax1.legend(loc="lower right", fontsize=8)

# 2. Rechter Plot: Klang-Signatur (Starship Dauerschub vs. Impuls-Explosion)
t = [x * 0.2 for x in range(250)]  # 0 bis 50 Sekunden
sig_starship = [math.sin(2 * math.pi * 1.2 * ti) * (0.85 if 2 <= ti <= 46 else 0.05) + random.gauss(0, 0.08) for ti in t]
sig_explosion = [(1.4 * math.exp(-3.5 * (ti - 5.0)) * math.sin(2 * math.pi * 3.0 * (ti - 5.0)) if ti >= 5.0 else 0.0) + random.gauss(0, 0.05) for ti in t]

ax2.plot(t, [s + 1.5 for s in sig_starship], color="#2ca02c", lw=1.2, label="SpaceX Starship (12 Hz Dauerschub, ~45s)")
ax2.plot(t, [e - 1.5 for e in sig_explosion], color="#d62728", lw=1.2, label="Impuls-Explosion (N-Welle, <0.5s)")
ax2.set_yticks([1.5, -1.5]); ax2.set_yticklabels(["Raketenstart\n(Dauerschub)", "Explosion\n(Kurzimpuls)"])
ax2.set_title("Akustischer Fingerabdruck: Start vs. Explosion")
ax2.set_xlabel("Zeit (Sekunden)")
ax2.grid(True, alpha=0.3); ax2.legend(loc="upper right", fontsize=8)

plt.tight_layout()
out = "/home/nick/mika_v2/mika_seismo_map.png"
plt.savefig(out, dpi=150)
print(f"Bild erstellt: {out}")
