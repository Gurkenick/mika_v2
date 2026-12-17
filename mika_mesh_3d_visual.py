import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

DRONES = [
    (2.0, 2.0, 0.4), (6.0, 2.5, 0.5), (10.0, 2.0, 0.4),
    (2.5, 8.0, 0.5), (6.5, 8.5, 0.6), (10.0, 7.5, 0.4)
]
BASE = (6.0, 5.0, 0.0)      # Zentrale Bodenstation / Frühwarn-Hub
EVENT = (5.8, 5.2, 1.8)     # Erkanntes 3D-Ereignis

fig = plt.figure(figsize=(10, 7.5))
ax = fig.add_subplot(111, projection="3d")

# Bodenstation einzeichnen
ax.scatter(*BASE, color="#111111", marker="^", s=160, label="Bodenstation (Frühwarn-Hub)", zorder=6)

# Sensor-Drohnen, Sichtkegel-Linien zum Ereignis & Mesh-Relais zur Basis
for i, (dx, dy, dz) in enumerate(DRONES, 1):
    ax.scatter(dx, dy, dz, color="#1f77b4", s=80, zorder=5)
    ax.text(dx + 0.15, dy + 0.15, dz + 0.05, f"D#{i}", fontsize=8, fontweight="bold")
    # Sensor-Erfassungsstrahl zum 3D-Ereignis
    ax.plot([dx, EVENT[0]], [dy, EVENT[1]], [dz, EVENT[2]], "--", color="#2ca02c", lw=1.2, alpha=0.8,
            label="Sensor-Sichtstrahl (3D-Peilung)" if i == 1 else "")
    # Mesh-Relais-Verbindung zur Bodenstation
    ax.plot([dx, BASE[0]], [dy, BASE[1]], [dz, BASE[2]], ":", color="#1f77b4", lw=1.0, alpha=0.6,
            label="Mesh-Relais-Link (Boden)" if i == 1 else "")

# 3D-Ereignis (Schnittpunkt der Sensor-Peilungen)
ax.scatter(*EVENT, color="#d62728", marker="*", s=240, zorder=7, label="3D-Ereignis-Schnittpunkt (5.8, 5.2, H:1.8km)")

ax.set_xlim(0, 12); ax.set_ylim(0, 10); ax.set_zlim(0, 2.5)
ax.set_xlabel("Ost-West (km)"); ax.set_ylabel("Nord-Süd (km)"); ax.set_zlabel("Höhe (km)")
ax.set_title("MIKA 3D-Sensor-Mesh: Triangulation, Sichtkegel & Relais-Netz", fontsize=11)
ax.legend(loc="upper left", fontsize=8)

out = "/home/nick/mika_v2/mika_drone_mesh_3d.png"
plt.tight_layout()
plt.savefig(out, dpi=150)
print(f"3D-Raumkarte erstellt: {out}")
