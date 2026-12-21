import subprocess, sys, time, re, os

name = sys.argv[1]
est_sec = float(sys.argv[2])
cmd = sys.argv[3:]
status_file = "/tmp/mika_status.txt"
log_file = f"/tmp/mika_{name}.log"

t0 = time.time()
proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
pct = 0

with open(log_file, "w") as lf:
    while proc.poll() is None:
        elapsed = time.time() - t0
        # Zeitbasierte Schaetzung (bis max 95%), falls der Befehl selbst keine % ausgibt
        time_pct = min(95, int((elapsed / max(1.0, est_sec)) * 100))
        pct = max(pct, time_pct)
        eta = max(0, int(est_sec - elapsed)) if pct < 95 else 5
        with open(status_file, "w") as sf:
            sf.write(f"TASK [{name}]: {pct}% | ETA: ~{eta}s")
        time.sleep(0.5)

    out, _ = proc.communicate()
    lf.write(out or "")

rc = proc.returncode
state = "100% Fertig" if rc == 0 else f"Fehler (Exit {rc})"
with open(status_file, "w") as sf:
    sf.write(f"TASK [{name}]: {state} ({int(time.time() - t0)}s)")
os.system(f'DISPLAY=:0 notify-send "MIKA Task: {name}" "{state}" 2>/dev/null')
