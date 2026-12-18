import os
import time

def read_cpu_ticks():
    cores = {}
    with open("/proc/stat", "r") as f:
        for line in f:
            if line.startswith("cpu") and line[3].isdigit():
                parts = line.split()
                vals = [int(x) for x in parts[1:8]]
                idle = vals[3] + vals[4]
                total = sum(vals)
                cores[parts[0]] = (total - idle, total)
    return cores

def check_kernel_harmony():
    c1 = read_cpu_ticks()
    time.sleep(0.5)
    c2 = read_cpu_ticks()

    usages = []
    for k in sorted(c1.keys()):
        d_act = c2[k][0] - c1[k][0]
        d_tot = max(1, c2[k][1] - c1[k][1])
        usages.append(round((d_act / d_tot) * 100.0, 1))

    avg_cpu = sum(usages) / len(usages)
    max_cpu = max(usages)
    # Kern-Symmetrie (1.00 = alle Kerne gleichmäßig ruhig, kein hängender Einzelkern)
    sym_lambda = round(1.0 - ((max_cpu - avg_cpu) / 100.0), 3)

    # RAM & Swap-Harmonie
    mem = {}
    with open("/proc/meminfo") as f:
        for line in f:
            p = line.split()
            mem[p[0].rstrip(":")] = int(p[1])
    ram_free_pct = round((mem["MemAvailable"] / mem["MemTotal"]) * 100.0, 1)
    swap_used_mb = round((mem["SwapTotal"] - mem["SwapFree"]) / 1024.0, 1)

    # Scheduler-Warteschlange (laufende vs. gesamt Prozesse)
    load_1m = os.getloadavg()[0]
    n_cores = len(usages)
    sched_lambda = round(1.0 - min(0.9, load_1m / (n_cores * 2.0)), 3)

    # Gesamt-Kernel-Harmonie
    kernel_harmony = round((sym_lambda * 0.45) + (sched_lambda * 0.35) + ((ram_free_pct / 100.0) * 0.20), 3)

    print("=== MIKA KERNEL-HARMONIE-AUDIT (GURKENICK) ===")
    print(f"Kernel-Version   : {os.uname().release}")
    print(f"CPU-Kerne ({n_cores}x)   : {usages} % (Ø {avg_cpu:.1f}%)")
    print(f"Kern-Symmetrie   : λ_sym   = {sym_lambda} (kein klemmender Einzelkern)")
    print(f"Scheduler-Ruhe   : λ_sched = {sched_lambda} (Load 1m: {load_1m:.2f})")
    print(f"RAM verfügbar    : {ram_free_pct}% frei | Swap belegt: {swap_used_mb} MB")
    print(f"GESAMT-HARMONIE  : Λ_Kernel = {kernel_harmony} ({'HARMONISCH (GRÜN)' if kernel_harmony >= 0.85 else 'LAST AKTIV'})")

if __name__ == "__main__":
    check_kernel_harmony()
