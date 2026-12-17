import subprocess
import struct
import math

def analyze_pioneer_fan_500hz():
    # Ultrakurz-Check (1 Sekunde, 8 kHz Mono -> winzige 16 KB im RAM)
    cmd = ["arecord", "-D", "default", "-f", "S16_LE", "-r", "8000", "-c", "1", "-d", "1", "-q"]
    try:
        raw = subprocess.check_output(cmd, stderr=subprocess.DEVNULL)
        if not raw or len(raw) < 100:
            return 0.0, 0.0
        count = len(raw) // 2
        samples = struct.unpack(f"<{count}h", raw[:count*2])
        rms = round(math.sqrt(sum(s * s for s in samples) / count), 1)

        # Goertzel-Filter exakt auf 500 Hz (Pioneer-Lüfter-Signatur)
        w = 2.0 * math.pi * 500.0 / 8000.0
        coeff = 2.0 * math.cos(w)
        s_prev = s_prev2 = 0.0
        for x in samples[:2048]:
            s = x + coeff * s_prev - s_prev2
            s_prev2, s_prev = s_prev, s
        fan_500hz = round(math.sqrt(max(0.0, s_prev2**2 + s_prev**2 - coeff * s_prev * s_prev2)) / 1000.0, 1)
        return rms, fan_500hz
    except Exception:
        return 0.0, 0.0
