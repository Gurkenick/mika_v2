# MIKA Analog-Zeitraffer: Krusten-Spannungszyklus in verschiedenen Fluessigkeiten (Stokes-Skalierung)

# Zähigkeit (Viskositaet in Pa*s) & Dichte (kg/m3)
MEDIA = [
    ("Erdmantel (Asthenosphäre)", 1.0e20, 3300.0),
    ("Teer / Bitumen (20 °C)",    2.0e8,  1150.0),
    ("Zäher Honig / Silikonöl",   10.0,   1420.0),
    ("Glycerin (rein, 20 °C)",    1.48,   1260.0),
    ("Wasser (20 °C)",            0.001,  998.0),
]

REAL_YEARS = 100.0
REAL_SEC = REAL_YEARS * 365.25 * 86400.0
ETA_MANTLE = MEDIA[0][1]

print(f"=== MIKA FLÜSSIGKEITS-ZEITRAFFER (100 JAHRE KRUSTENDRIFT SKALIERT) ===\n")
for name, eta, rho in MEDIA:
    speedup = ETA_MANTLE / eta
    sim_sec = REAL_SEC / speedup
    if sim_sec > 86400:
        t_str = f"{sim_sec/86400:,.1f} Tage"
    elif sim_sec >= 1.0:
        t_str = f"{sim_sec:,.2f} Sekunden"
    else:
        t_str = f"{sim_sec*1000:,.4f} Millisekunden"
    print(f"{name:28s} | Zähigkeit: {eta:8.1e} Pa·s | Zeitraffer: {speedup:8.1e}x -> 100 Jahre dauern: {t_str}")
