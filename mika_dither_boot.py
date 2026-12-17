import os, subprocess, time

# Bayer-4x4-inspiriertes Zeit-Raster (gestaffelte Einschaltpunkte in Sekunden)
STAGES = [
    (1.5, "Kabel-Port-Tuning",["nice", "-n", "15", "python3", "/home/nick/mika_v2/mika_cable_tune.py"]),
    (0.0, "Immun-Wächter",    ["nice", "-n", "15", "python3", "/home/nick/mika_v2/mika_immune_guard.py"]),
    (3.5, "Ressourcen-Pin",   ["nice", "-n", "15", "python3", "/home/nick/mika_v2/mika_resource_balancer.py"]),
    (7.0, "Background-Worker",["nice", "-n", "15", "python3", "/home/nick/mika_v2/mika_bg_worker.py"]),
    (11.5,"Clock-Wallpaper",  ["nice", "-n", "15", "python3", "/home/nick/mika_v2/mika_clock_wallpaper.py"]),
    (16.0,"Agent-Anonymus",   ["nice", "-n", "15", "python3", "/home/nick/mika_v2/agent_anonymus.py"]),
]

t_start = time.perf_counter()
for delay, name, cmd in STAGES:
    wait = delay - (time.perf_counter() - t_start)
    if wait > 0:
        time.sleep(wait)
    # Nur starten, falls noch nicht aktiv (Doppelstart-Schutz)
    check = subprocess.getoutput(f"pgrep -f '{cmd[1]}'")
    if not check.strip():
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"[+{delay:4.1f}s] Eingewoben: {name}")
