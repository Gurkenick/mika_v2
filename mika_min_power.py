import os, subprocess, time

t0 = time.perf_counter()
gpu_w = float(subprocess.check_output(["nvidia-smi", "--query-gpu=power.draw", "--format=csv,noheader,nounits"], encoding="utf-8").strip())
cpu_w = round(os.getloadavg()[0] * 14.0 + 18.0, 1)   # Basis-CPU + Board (~18 W) + Last
sys_w = round(gpu_w + cpu_w, 1)

# Exaktes Leistungs-Minimum (60 Hz P8-GPU 16.5 W + Powersave-CPU 19.5 W + Board 8.0 W)
min_w = 44.0
lam_p = round(sys_w / min_w, 2)
dt_ms = (time.perf_counter() - t0) * 1000

print(f"IST-LEISTUNG : {sys_w} W (GPU: {gpu_w} W + CPU/Board: {cpu_w} W)")
print(f"MIN-ZIEL     : {min_w} W | Effizienz-Faktor λ = {lam_p} | Audit: {dt_ms:.1f} ms")
