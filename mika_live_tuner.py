
_mika_locked_silent = False

def predictive_sleep(fps_history, current_gpu_util):
    global _mika_locked_silent
    if len(fps_history) >= 3:
        trend = fps_history[-1] - fps_history[-3]
        # Starres Muster erkannt & Spiel laeuft rund -> komplett verstummen (30s Tiefschlaf, 0 Eingriffe)
        if trend >= 0 and fps_history[-1] >= 59 and current_gpu_util < 85:
            _mika_locked_silent = True
            return 30.0
        # Nur aufwachen, wenn ein echter Einbruch droht
        if trend < -3 or current_gpu_util >= 90:
            _mika_locked_silent = False
            return 1.5
    return 15.0 if _mika_locked_silent else 3.0

import os, time, subprocess, re

conf_path = os.path.expanduser("~/.config/MangoHud/MangoHud.conf")
cur_fps = 60
gpu_hist = []

while os.path.exists("/tmp/mika_gaming.lock"):
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=utilization.gpu,memory.used,temperature.gpu", "--format=csv,noheader,nounits"],
            text=True, timeout=2
        ).strip()
        gpu_util, vram_used, gpu_temp = [int(x.strip()) for x in out.split(",")]

        # Gleitender 3er-Mittelwert gegen kurze Messspitzen
        gpu_hist.append(gpu_util)
        gpu_hist = gpu_hist[-3:]
        avg_gpu = sum(gpu_hist) / len(gpu_hist)

        new_fps = cur_fps
        if avg_gpu >= 93 or vram_used >= 5500 or gpu_temp >= 83:
            new_fps = max(45, cur_fps - 10)
            state = "Schutz aktiv"
        elif len(gpu_hist) == 3 and avg_gpu <= 72 and vram_used < 4800 and gpu_temp < 78:
            new_fps = min(120, cur_fps + 10)
            state = "Reserve frei"
        else:
            state = "Ruhig"

        # Nur schreiben, wenn sich das Limit wirklich aendert (verhindert MangoHud-Reload-Spikes)
        if new_fps != cur_fps and os.path.exists(conf_path):
            txt = open(conf_path).read()
            txt = re.sub(r"fps_limit=\d+", f"fps_limit={new_fps}", txt)
            open(conf_path, "w").write(txt)
            cur_fps = new_fps

        with open("/tmp/mika_status.txt", "w") as sf:
            sf.write(f"LIVE-TUNER: {cur_fps} FPS ({state} | GPU {avg_gpu:.0f}% | {gpu_temp}°C | VRAM {vram_used}MB)")
    except Exception:
        pass
    time.sleep(5)
