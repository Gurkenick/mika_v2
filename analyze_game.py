import glob, os, csv, statistics

files = sorted(glob.glob("/home/nick/mika_v2/game_logs/*[!y].csv"), key=os.path.getmtime, reverse=True)
if not files:
    print("Keine Logdateien gefunden. Starte ein Spiel und drücke F9.")
    exit(0)

latest = files[0]
with open(latest) as f:
    lines = [line.strip() for line in f if line.strip()]

# Header-Zeile mit 'fps' und 'frametime' suchen
header_idx = next((i for i, l in enumerate(lines) if "fps" in l and "frametime" in l), None)
if header_idx is None or header_idx + 1 >= len(lines):
    print(f"Logdatei {os.path.basename(latest)} enthält noch keine Frame-Daten (bitte im Spiel F9 drücken).")
    exit(0)

rows = list(csv.DictReader(lines[header_idx:]))
fps = [float(r["fps"]) for r in rows if r.get("fps")]
ft = [float(r["frametime"]) for r in rows if r.get("frametime")]
vram = [float(r["vram"]) for r in rows if r.get("vram")]

if not ft:
    print("Keine gültigen Frame-Times aufgezeichnet.")
    exit(0)

fps_s = sorted(fps)
p01 = fps_s[max(0, int(len(fps_s) * 0.01))]
med_ft = statistics.median(ft)
spikes = sum(1 for x in ft if x > med_ft * 2.0)

print(f"Log: {os.path.basename(latest)} ({len(ft)} Frames)")
print(f"Median: {1000/med_ft:.1f} FPS | 1% Low: {p01:.1f} FPS")
print(f"Max Spike: {max(ft):.1f} ms | Spikes (>2x Median): {spikes} | Max VRAM: {max(vram) if vram else 0:.2f} GB")
