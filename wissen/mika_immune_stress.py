import os, subprocess, time

def snap():
    hz = subprocess.getoutput("DISPLAY=:0 xrandr --current | awk '/\\*/{for(i=1;i<=NF;i++) if($i~/\\*/) print $i}'")
    gpu = subprocess.getoutput("nvidia-smi --query-gpu=pstate,power.limit,power.draw --format=csv,noheader")
    gov = open("/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor").read().strip()
    w_cnt = len([p for p in subprocess.getoutput("pgrep -af mika_clock_wallpaper.py").splitlines() if "pgrep" not in p])
    g_cnt = len([p for p in subprocess.getoutput("pgrep -af mika_immune_guard.py").splitlines() if "pgrep" not in p])
    return hz, gpu, gov, w_cnt, g_cnt

print("=== ZYKLUS 1: KLON-SCHUTZ ===")
for _ in range(3):
    subprocess.Popen(["python3", "/home/nick/mika_v2/mika_immune_guard.py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.Popen(["python3", "/home/nick/mika_v2/mika_clock_wallpaper.py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.5)
hz, gpu, gov, w_cnt, g_cnt = snap()
print(f"Instanzen: Wallpaper={w_cnt} | Guard={g_cnt} -> {'BESTANDEN' if w_cnt==1 and g_cnt==1 else 'WARNUNG'}")

print("\n=== ZYKLUS 2: FIEBER-SIMULATION (165Hz + PERFORMANCE) ===")
t0 = time.perf_counter()
fake_game = subprocess.Popen(["bash", "-c", "exec -a reaper sleep 8"])
reacted = False
for _ in range(20):
    time.sleep(0.4)
    hz, gpu, gov, _, _ = snap()
    if "164.83" in hz and "190.00" in gpu and gov == "performance":
        reacted = True
        break
dt = time.perf_counter() - t0
print(f"Reaktion: {dt:.1f}s | Hz: {hz} | GPU: {gpu} | CPU: {gov} -> {'BESTANDEN' if reacted else 'FEHLER'}")
fake_game.wait()

print("\n=== ZYKLUS 3: HOMÖOSTASE-RÜCKKEHR (60Hz + P8 ECO) ===")
time.sleep(14)
hz, gpu, gov, _, _ = snap()
print(f"Ruhezustand: Hz: {hz} | GPU: {gpu} | CPU: {gov} -> {'BESTANDEN' if '59.95' in hz and 'P8' in gpu and gov=='powersave' else 'PRÜFEN'}")
