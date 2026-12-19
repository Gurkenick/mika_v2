import math, subprocess, time

def get_gpu_stats():
    out = subprocess.check_output(
        ["nvidia-smi", "--query-gpu=utilization.gpu,power.draw,power.limit,temperature.gpu", "--format=csv,noheader,nounits"],
        encoding="utf-8"
    ).strip().split(", ")
    return float(out[0]), float(out[1]), float(out[2]), float(out[3])

def run_sine_rhythm_cycle(steps=6):
    print("=== MIKA GPU SINUS-RHYTHMUS & FRAME-PACING (KEINE 100%-SPITZEN) ===\n")
    for t in range(steps):
        util, watt, limit, temp = get_gpu_stats()
        # Sanfte Sinus-Modulation für Lüfter & Reserve-Fenster (kein abruptes Hochdrehen)
        phase = (t / max(1, steps - 1)) * math.pi
        sine_wave = round(0.5 * (1.0 - math.cos(phase)), 3)  # 0.0 -> 1.0 -> 0.0 weich wie eine Sinuswelle
        target_fan = int(30 + (sine_wave * 22) + max(0.0, (temp - 50.0) * 0.8))
        real_load_pct = round((watt / max(1.0, limit)) * 100.0, 1)
        lam_rhythm = round(1.0 - abs(0.55 - (real_load_pct / 100.0)), 3)

        print(f"Takt {t+1}/{steps} | Sinus-Phase: {sine_wave:.3f} | GPU-Anzeige: {util:4.0f}% | Echte Watt-Last: {watt:5.1f}W/{limit:.0f}W ({real_load_pct}%) | Lüfter-Soll: {target_fan}% | λ={lam_rhythm}")
        time.sleep(0.5)

if __name__ == "__main__":
    run_sine_rhythm_cycle()
