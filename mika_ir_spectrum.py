import math

# Wien'sches Verschiebungsgesetz: lambda_max (um) = 2897.8 / T (Kelvin)
# Stefan-Boltzmann-Gesetz: Strahlungsleistung P = sigma * A * T^4
SIGMA = 5.670374e-8

SOURCES = [
    ("Kalter Nachthimmel (Hintergrund)", -40.0, 1.0),
    ("Kolbenmotor / Kleindrohne",        180.0, 0.05),
    ("Verkehrsflugzeug (Turbofan)",      650.0, 0.8),
    ("Nachbrenner / Raketentriebwerk",  1600.0, 1.2),
]

print("=== MIKA INFRAROT- & SPEKTRAL-SIGNATUR-ANALYSE (WIEN & STEFAN-BOLTZMANN) ===\n")
for name, temp_c, area_m2 in SOURCES:
    tk = temp_c + 273.15
    lam_um = 2897.8 / tk
    power_w = SIGMA * area_m2 * (tk ** 4)
    band = "LWIR (Hintergrund)" if lam_um > 8.0 else ("MWIR (3-5 um CO2-Spike!)" if lam_um > 2.5 else "SWIR (Extrem hell!)")
    print(f"{name:34s} | {temp_c:6.0f} °C | Peak: {lam_um:5.2f} µm [{band:23s}] | Strahlung: {power_w:10,.1f} W")
