import math, time
from obspy import UTCDateTime
from obspy.clients.fdsn import Client

# 1. Halb-Bahn-Berechnung (nur Aufstiegsphase bis Scheitelpunkt vy <= 0)
def half_orbit_predict(v0, angle_deg, dt=0.01):
    t0 = time.perf_counter()
    rad = math.radians(angle_deg)
    vx, vy = v0 * math.cos(rad), v0 * math.sin(rad)
    x, y, t = 0.0, 0.0, 0.0
    g = 9.81
    while vy > 0:  # Stoppt exakt am Scheitelpunkt!
        x += vx * dt
        y += vy * dt
        vy -= g * dt
        t += dt
    calc_us = (time.perf_counter() - t0) * 1e6
    return x * 2.0, y, t * 2.0, calc_us

dist_m, apex_m, flight_s, us = half_orbit_predict(v0=650.0, angle_deg=48.0)
print("=== MIKA HALB-BAHN-PROJEKTION (SCHEITELPUNKT-ABBRUCH) ===")
print(f"Scheitelhöhe: {apex_m/1000:.2f} km | Max. Reichweite (2x Aufstieg): {dist_m/1000:.2f} km | Flugzeit: {flight_s:.1f}s | Rechenzeit: {us:.0f} µs\n")

# 2. Echter Doppel-Sensor-Abruf nahe Neuötting: AM.R06C4 (EHZ = Boden, HDF = Infraschall-Luft)
client = Client("RASPISHAKE")
t_end = UTCDateTime.now() - 900
st = client.get_waveforms("AM", "R06C4", "00", "EHZ,HDF", t_end - 30, t_end)
print("=== LIVE-DATEN STATION AM.R06C4 (WASSERBURG / INN-SALZACH) ===")
for tr in st:
    print(f"Kanal {tr.stats.channel} ({'Boden-Seismik' if tr.stats.channel=='EHZ' else 'Luft-Infraschall'}): {tr.stats.npts} Samples @ {tr.stats.sampling_rate} Hz | Peak: {max(abs(tr.data)):.0f}")
