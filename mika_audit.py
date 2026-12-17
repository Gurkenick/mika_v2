import os, py_compile, subprocess, glob, csv, statistics
import os
import os
import subprocess
if os.path.exists("/tmp/mika_gaming.lock"):
    if subprocess.run(["pgrep", "-f", "proton|wine|Shipping"], capture_output=True).returncode != 0:
        os.remove("/tmp/mika_gaming.lock")

print("=== MIKA SYSTEM- & FEHLER-AUDIT ===")
errors = []
warnings = []

# 1. Python-Syntax & Bash-Syntax aller MIKA-Skripte pruefen
py_files = glob.glob("/home/nick/mika_v2/*.py")
for f in sorted(py_files):
    try:
        py_compile.compile(f, doraise=True)
        print(f"[OK] Python: {os.path.basename(f)}")
    except Exception as e:
        errors.append(f"Syntaxfehler in {os.path.basename(f)}: {e}")

sh_files = glob.glob("/home/nick/mika_v2/*.sh")
for f in sorted(sh_files):
    res = subprocess.run(["bash", "-n", f], capture_output=True, text=True)
    if res.returncode == 0:
        print(f"[OK] Bash:   {os.path.basename(f)}")
    else:
        errors.append(f"Bash-Fehler in {os.path.basename(f)}: {res.stderr.strip()}")

# 2. Assets & Cache-Dateien pruefen
assets = [
    ("/home/nick/mika_v2/earth_bluemarble.jpg", 50000),
    ("/home/nick/mika_v2/earth_clouds_4k.png", 100000),
    ("/home/nick/mika_v2/mika_milkyway.jpg", 50000),
    ("/home/nick/mika_v2/mika_clock_wall.png", 100000),
]
for path, min_sz in assets:
    if os.path.exists(path) and os.path.getsize(path) >= min_sz:
        print(f"[OK] Asset:  {os.path.basename(path)} ({os.path.getsize(path)//1024} KB)")
    else:
        warnings.append(f"Asset fehlt oder zu klein: {path}")

# 3. Locks & haengende Prozesse pruefen
for lock in ["/tmp/mika_worker.lock", "/tmp/mika_gaming.lock"]:
    if os.path.exists(lock):
        warnings.append(f"Aktive Sperrdatei gefunden: {lock}")

# 4. Letztes Gaming-Log auswerten
logs = sorted(glob.glob("/home/nick/mika_v2/game_logs/*[!y].csv"), key=os.path.getmtime, reverse=True)
game_summary = "Kein Spiel-Log"
if logs:
    with open(logs[0]) as f:
        lines = [l.strip() for l in f if l.strip()]
    h_idx = next((i for i, l in enumerate(lines) if "fps" in l and "frametime" in l), None)
    if h_idx is not None and h_idx + 1 < len(lines):
        rows = list(csv.DictReader(lines[h_idx:]))
        ft = [float(r["frametime"]) for r in rows if r.get("frametime")]
        fps = [float(r["fps"]) for r in rows if r.get("fps")]
        if ft:
            med_ft = statistics.median(ft)
            p01 = sorted(fps)[max(0, int(len(fps) * 0.01))]
            spikes = sum(1 for x in ft if x > med_ft * 2.0)
            game_summary = f"Game: {1000/med_ft:.0f} FPS (1% Low: {p01:.0f} | Spikes: {spikes})"
            print(f"[OK] {game_summary}")

# 5. Ergebnis zusammenfassen & in MIKA-Status schreiben
print("\n--- AUDIT-ERGEBNIS ---")
if not errors and not warnings:
    msg = f"Audit OK (0 Fehler) | {game_summary}"
    print(f"ALLES SAUBER! {msg}")
else:
    for e in errors: print(f"[FEHLER]  {e}")
    for w in warnings: print(f"[WARNUNG] {w}")
    msg = f"Audit: {len(errors)} Fehler, {len(warnings)} Warnungen"

with open("/tmp/mika_status.txt", "w") as sf:
    sf.write(msg)
