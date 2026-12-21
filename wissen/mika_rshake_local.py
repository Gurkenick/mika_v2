from obspy import UTCDateTime
from obspy.clients.fdsn import Client

client = Client("RASPISHAKE")
t_end = UTCDateTime.now() - 600
t_start = t_end - 60

# Suche alle aktiven Raspberry-Shake-Stationen im Umkreis von 100 km um Neuötting (48.24 N, 12.68 E)
inv = client.get_stations(network="AM", latitude=48.24, longitude=12.68, maxradius=1.0, level="channel")
print("=== AKTIVE RASPBERRY-SHAKE-KNOTEN IM UMKREIS (OBERBAYERN / INN-SALZACH) ===\n")
for net in inv:
    for sta in net:
        chans = ", ".join(sorted(set(c.code for c in sta)))
        print(f"Station: AM.{sta.code} | Ort: {sta.latitude:.3f}°N, {sta.longitude:.3f}°E | Kanäle: [{chans}]")
