from obspy import UTCDateTime
from obspy.clients.fdsn import Client
import matplotlib.pyplot as plt

print("Verbinde mit offenem FDSN-Archiv (EarthScope / Raspberry Shake)...")
# Echter Abruf einer oeffentlichen Referenzstation (z.B. IU.ANMO oder Raspberry Shake AM)
client = Client("IRIS")
t_end = UTCDateTime.now() - 3600  # Letzte volle Stunde (garantiert verfuegbar)
t_start = t_end - 120             # 120 Sekunden Echtzeit-Rohdaten

st = client.get_waveforms("IU", "ANMO", "00", "BHZ", t_start, t_end)
st.detrend("linear")
st.filter("bandpass", freqmin=0.5, freqmax=15.0)  # Filtert genau den Seismo-Akustik-Bereich (0.5 - 15 Hz)

tr = st[0]
print(f"Echte Station geladen: {tr.id} | Abtastrate: {tr.stats.sampling_rate} Hz | Samples: {tr.stats.npts}")
print(f"Startzeit (UTC): {tr.stats.starttime} | Max. Amplitude: {max(abs(tr.data)):.1f} Counts")

# Wellenform & Spektrogramm zeichnen
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 6))
times = tr.times()
ax1.plot(times, tr.data, color="#1f77b4", lw=0.8)
ax1.set_title(f"Echte FDSN-Seismik-Rohdaten ({tr.id} | Bandpass 0.5–15 Hz)")
ax1.set_ylabel("Bodenbewegung (Counts)")
ax1.grid(True, alpha=0.3)

ax2.specgram(tr.data, NFFT=256, Fs=tr.stats.sampling_rate, noverlap=128, cmap="inferno")
ax2.set_title("Live-Frequenzspektrogramm (Klang- & Vibrations-Fingerabdruck)")
ax2.set_xlabel("Zeit (Sekunden)")
ax2.set_ylabel("Frequenz (Hz)")
ax2.set_ylim(0, 15)

plt.tight_layout()
out = "/home/nick/mika_v2/mika_real_seismic.png"
plt.savefig(out, dpi=150)
print(f"Echtzeit-Auswertung gespeichert: {out}")
