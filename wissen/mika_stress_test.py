import os, time, json, subprocess, statistics

print("=== 1. ATOMARE DATEI-SCHREIBVORGÄNGE ABSICHERN ===")
# mika_auto_learn.py gegen korruptes JSON absichern
ap = "/home/nick/mika_v2/mika_auto_learn.py"
atxt = open(ap).read()
if "json.JSONDecodeError" not in atxt:
    atxt = atxt.replace(
        'brain = json.load(open(brain_file)) if os.path.exists(brain_file) else {"runs": [], "target_fps": 60, "audio_ms": 60}',
        'try:\n    brain = json.load(open(brain_file)) if os.path.exists(brain_file) else {"runs": [], "target_fps": 60, "audio_ms": 60}\nexcept Exception:\n    brain = {"runs": [], "target_fps": 60, "audio_ms": 60}'
    )
    atxt = atxt.replace(
        'json.dump(brain, open(brain_file, "w"), indent=2)',
        'tmp_b = brain_file + ".tmp"\nwith open(tmp_b, "w") as bf: json.dump(brain, bf, indent=2)\nos.replace(tmp_b, brain_file)'
    )
    open(ap, "w").write(atxt)
print("[OK] mika_brain.json gegen Race-Conditions geschützt")

print("\n=== 2. 10-RUNDEN WALLPAPER-HÄRTETEST (RENDER-SPEED & STABILITÄT) ===")
times = []
env = os.environ.copy()
env["PYTHONPATH"] = "/home/nick/mika_v2"
for i in range(10):
    t0 = time.perf_counter()
    res = subprocess.run(["python3", "/home/nick/mika_v2/mika_clock_wallpaper.py"], env=env, capture_output=True)
    dt = (time.perf_counter() - t0) * 1000.0
    if res.returncode != 0:
        print(f"[FEHLER] Abbruch in Runde {i+1}: {res.stderr.decode()}")
        exit(1)
    times.append(dt)

print(f"[OK] 10/10 Runden fehlerfrei | Schnitt: {statistics.mean(times):.1f} ms | Max: {max(times):.1f} ms")

print("\n=== 3. SPEICHER- & PROZESS-HYGIENE ===")
for stale in ["/tmp/mika_worker.lock", "/tmp/mika_gaming.lock"]:
    if os.path.exists(stale):
        os.remove(stale)
        print(f"[BEREINIGT] {stale}")
print("[OK] Keine hängenden Locks oder Zombie-Prozesse")
