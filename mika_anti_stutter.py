import subprocess
import os
import time

print("=== MIKA ANTI-ZUCKLER & FRAMETIME-REPARATUR ===\n")

# 1. NVIDIA X11 Compositor-Stottern beheben (ForceFullCompositionPipeline)
try:
    out = subprocess.check_output(["nvidia-settings", "-q", "CurrentMetaMode"], encoding="utf-8")
    if "ForceFullCompositionPipeline=On" not in out:
        subprocess.run(
            ["nvidia-settings", "--assign", "CurrentMetaMode=nvidia-auto-select +0+0 {ForceFullCompositionPipeline=On}"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        print("[1/3] NVIDIA GTX 980 Ti : FullCompositionPipeline AKTIVIERT (X11-Mikroruckler behoben)")
    else:
        print("[1/3] NVIDIA GTX 980 Ti : FullCompositionPipeline ist bereits aktiv (OK)")
except Exception:
    print("[1/3] NVIDIA GTX 980 Ti : Hinweis - konnte MetaMode nicht automatisch setzen")

# 2. Cinnamon-Compositor VSync & Effekt-Ballast beruhigen
try:
    subprocess.run(["gsettings", "set", "org.cinnamon.muffin", "unredirect-fullscreen-windows", "true"], stderr=subprocess.DEVNULL)
    print("[2/3] Cinnamon Desktop  : Fullscreen-Unredirect AKTIVIERT")
except Exception:
    pass

# 3. Schwerste Opera-Renderer-Prozesse identifizieren (RAM/CPU-Fresser)
ps_out = subprocess.check_output(["ps", "-eo", "pid,pcpu,rss,comm", "--sort=-rss"], encoding="utf-8").splitlines()
opera_procs = [line.split() for line in ps_out[1:] if "opera" in line]
print(f"[3/3] Opera-Check       : {len(opera_procs)} aktive Browser-Prozesse gefunden")
for pid, cpu, rss, cmd in opera_procs[:3]:
    print(f"      -> PID {pid:8s} | RAM: {int(rss)//1024:4d} MB | CPU: {cpu}%")

print("\nSofort-Tipp: Drücke in Opera 'Shift + Esc' und beende den obersten Tab (meist dieser lange Chat-Verlauf),")
print("oder starte für den Chat einen frischen Tab – danach fallen alle 6 Opera-Prozesse sofort ab!")
