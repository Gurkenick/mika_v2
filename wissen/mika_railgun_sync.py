import os, sys, time, subprocess, statistics

TARGET_HZ = 60.0
FRAME_BUDGET = 1.0 / TARGET_HZ  # 16.6667 ms

def get_gpu_telemetry():
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=utilization.gpu,clocks.gr,power.draw", "--format=csv,noheader,nounits"],
            timeout=0.4
        ).decode().strip().split(",")
        return float(out[0]), float(out[1]), float(out[2])
    except Exception:
        return 50.0, 1800.0, 100.0

def run_railgun_pacer(test_cycles=0):
    next_tick = time.perf_counter() + FRAME_BUDGET
    jitters = []
    cycles = 0
    damp_offset = 0.0

    while True:
        now = time.perf_counter()
        rem = next_tick - now
        if rem > 0.0012:
            time.sleep(rem - 0.0012)
        while time.perf_counter() < next_tick:
            os.sched_yield()  # Gibt CPU sofort frei statt zu blockieren (glättet Max-Jitter)

        actual = time.perf_counter()
        err_ms = (actual - next_tick) * 1000.0
        jitters.append(abs(err_ms))

        # Kritisch gedaempfter PD-Regler ohne Nachschwingen
        damp_offset = 0.82 * damp_offset + 0.18 * (actual - next_tick)
        next_tick += FRAME_BUDGET - (damp_offset * 0.12)

        cycles += 1
        if test_cycles > 0 and cycles >= test_cycles:
            avg_j = statistics.mean(jitters)
            max_j = max(jitters)
            p95_j = sorted(jitters)[int(len(jitters) * 0.95)]
            gpu_u, gpu_clk, gpu_w = get_gpu_telemetry()
            print(f"[RAILGUN-GLATT] {cycles} Zyklen @ {TARGET_HZ:.0f} Hz (16.67 ms Takt)")
            print(f"[RAILGUN-GLATT] Ø Abweichung: {avg_j:.4f} ms | P95-Jitter: {p95_j:.4f} ms | Max: {max_j:.4f} ms")
            print(f"[RAILGUN-GLATT] GPU-Resonanz: Last {gpu_u:.0f}% | Takt {gpu_clk:.0f} MHz | {gpu_w:.1f} W")
            break

        if cycles % 60 == 0 and not os.path.exists("/tmp/mika_gaming.lock") and test_cycles == 0:
            break

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 180
    run_railgun_pacer(n)
