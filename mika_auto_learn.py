import glob, os, csv, statistics, json, re

brain_file = "/home/nick/mika_v2/mika_brain.json"
wrapper_file = "/home/nick/mika_v2/mika_game_wrapper.sh"

try:
    brain = json.load(open(brain_file)) if os.path.exists(brain_file) else {"runs": [], "target_fps": 60, "audio_ms": 60}
except Exception:
    brain = {"runs": [], "target_fps": 60, "audio_ms": 60}

logs = sorted(glob.glob("/home/nick/mika_v2/game_logs/*[!y].csv"), key=os.path.getmtime, reverse=True)
if not logs:
    print("Noch kein neues Spiel-Log gefunden.")
    exit(0)

latest = logs[0]
with open(latest) as f:
    lines = [l.strip() for l in f if l.strip()]

h_idx = next((i for i, l in enumerate(lines) if "fps" in l and "frametime" in l), None)
if h_idx is None or h_idx + 1 >= len(lines):
    print("Log enthält noch keine abgeschlossenen Frame-Daten.")
    exit(0)

rows = list(csv.DictReader(lines[h_idx:]))
raw_ft = [float(r["frametime"]) for r in rows if r.get("frametime")]
raw_fps = [float(r["fps"]) for r in rows if r.get("fps")]
# Erste & letzte 10% (Lade-/Menue-Frames) sowie extreme Lade-Ausreisser (>120ms) herausfiltern
cut = max(1, len(raw_ft) // 10)
ft = [x for x in raw_ft[cut:-cut] if x < 120.0] or raw_ft
fps = [1000.0 / x for x in ft if x > 0]

if not ft:
    exit(0)

# Messspitzen-Weichzeichner (gleitender 3-Frame-Durchschnitt gegen Einzel-Spikes)
ft_smooth = [sum(ft[max(0, i-1):i+2]) / len(ft[max(0, i-1):i+2]) for i in range(len(ft))]
med_fps = 1000.0 / statistics.median(ft_smooth)
p01_fps = sorted(fps)[max(0, int(len(fps) * 0.01))]
spikes = sum(1 for x in ft if x > statistics.median(ft) * 2.0)
spike_rate = (spikes / len(ft)) * 100.0

# Lern-Entscheidung auf Basis der letzten Messung
cur_limit = brain.get("target_fps", 60)
cur_audio = brain.get("audio_ms", 60)

if spike_rate > 3.0 or p01_fps < cur_limit * 0.72:
    # Unruhige Frame-Times -> Limit & Audio-Puffer konservativer und glatter stellen
    new_limit = max(45, int((p01_fps + med_fps) / 2.0))
    new_limit = min(new_limit, cur_limit) if cur_limit > 45 else 45
    new_audio = min(100, cur_audio + 15)
    advice = f"Glättung erhöht (Limit {new_limit} FPS, Audio {new_audio}ms)"
elif spike_rate < 0.8 and p01_fps >= cur_limit * 0.90:
    # Butterweicher Lauf -> Limit schrittweise freigeben
    new_limit = min(165, cur_limit + 15)
    new_audio = max(50, cur_audio - 5)
    advice = f"Stabil! Limit erhöht auf {new_limit} FPS"
else:
    new_limit = cur_limit
    new_audio = cur_audio
    advice = f"Optimal kalibriert ({new_limit} FPS)"

brain["runs"].append({
    "log": os.path.basename(latest),
    "med_fps": round(med_fps, 1),
    "p01_fps": round(p01_fps, 1),
    "spikes": spikes
})
brain["runs"] = brain["runs"][-20:]
brain["target_fps"] = new_limit
brain["audio_ms"] = new_audio
tmp_b = brain_file + ".tmp"
with open(tmp_b, "w") as bf: json.dump(brain, bf, indent=2)
os.replace(tmp_b, brain_file)

# Gelernte Parameter direkt in mika_game_wrapper.sh uebernehmen
if os.path.exists(wrapper_file):
    wtxt = open(wrapper_file).read()
    wtxt = re.sub(r"fps_limit=\d+", f"fps_limit={new_limit}", wtxt)
    wtxt = re.sub(r"PULSE_LATENCY_MSEC=\d+", f"PULSE_LATENCY_MSEC={new_audio}", wtxt)
    open(wrapper_file, "w").write(wtxt)

summary = f"Med: {med_fps:.1f} FPS | 1% Low: {p01_fps:.1f} | Spikes: {spikes} -> {advice}"
print(f"=== MIKA AUTO-LEARN (Run #{len(brain['runs'])}) ===")
print(summary)
open("/tmp/mika_status.txt", "w").write(f"MIKA Learn: {med_fps:.0f} FPS | {advice}")
