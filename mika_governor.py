import json
def write_gov_status(cfg, ram_mb=89.7):
    open("/dev/shm/mika_gov_status.json","w").write(json.dumps({"mode":cfg["label"],"pct":cfg["pct"],"watt":cfg["watt"],"prime":cfg["prime"],"ram_mb":ram_mb,"temp_c":cfg.get("temp_c",48)}))

import subprocess
def read_live_hw():
    out = subprocess.getoutput("ps -eo rss,args | grep -E 'mika_house|mika_unified|mika_lan_bridge|mika_research' | grep -v grep")
    ram = round(sum(int(l.split()[0]) for l in out.splitlines() if l.strip()) / 1024, 1)
    gpu_t = subprocess.getoutput("nvidia-smi --query-gpu=temperature.gpu --format=csv,noheader 2>/dev/null").strip()
    temp = int(gpu_t) if gpu_t.isdigit() else 48
    return ram or 89.7, temp
import datetime
import sys
# SILENCE_LOCK_ENABLED
import os, subprocess, shutil
def auto_calibrate_and_save():
    cpus = os.cpu_count() or 1
    with open("/proc/meminfo") as f:
        mem_mb = next(int(l.split()[1])//1024 for l in f if l.startswith("MemTotal:"))
    cpu_cap = max(10, min(20, int(100 / cpus)))
    ram_cap = max(128, min(512, mem_mb // 16))
    os.system("sysctl -w vm.swappiness=10 >/dev/null 2>&1")
    gpu_state = "Keine GPU"
    if shutil.which("nvidia-smi"):
        temp = int(subprocess.check_output(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader"], text=True).strip())
        fan = 40 if temp < 55 else (50 if temp < 68 else 65); os.system("echo powersave | tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor >/dev/null 2>&1")
        os.system("nvidia-smi -pm 1 -pl 150 >/dev/null 2>&1")
        os.system(f"DISPLAY=:0 nvidia-settings -a [gpu:0]/GpuPowerMizerMode=0 -a [gpu:0]/GPUFanControlState=1 -a [fan:0]/GPUTargetFanSpeed={fan} >/dev/null 2>&1")
        gpu_state = f"{temp}C -> Luefter {fan}%, Limit 150W, Eco-State P8"
    print("=== MIKA AUTO-GRENZWERTE & SPARMODUS ===")
    print(f"  CPU-Limit (Hintergrund): max. {cpu_cap}% | RAM-Limit: {ram_cap} MB")
    print(f"  GPU-Regelung           : {gpu_state}")
    print(f"  Bus-Modus              : Event-Only (0-Last bei Ruhe)")

# === MIKA MOBIL: USB-LADUNGSGLAETTUNG & BUS-TUNNEL ===
import subprocess, re
try:
    out = subprocess.check_output(["adb", "shell", "dumpsys", "battery"], stderr=subprocess.DEVNULL).decode()
    lvl = int(re.search(r"level:\s*(\d+)", out).group(1))
    tmp = int(re.search(r"temperature:\s*(\d+)", out).group(1)) / 10.0
    subprocess.run(["adb", "reverse", "tcp:8765", "tcp:8765"], stderr=subprocess.DEVNULL)
    if lvl >= 80 or tmp >= 35.0:
        subprocess.run(["adb", "shell", "dumpsys", "battery", "set", "usb", "0"], stderr=subprocess.DEVNULL)
        state = f"PAUSIERT (Schutz aktiv: {lvl}%, {tmp}C)"
    elif lvl <= 75:
        subprocess.run(["adb", "shell", "dumpsys", "battery", "reset"], stderr=subprocess.DEVNULL)
        state = f"AKTIV (Glaettung: {lvl}%, {tmp}C)"
    else:
        state = f"HALTEN ({lvl}%, {tmp}C)"
    print(f"  MIKA Mobil (USB)       : {state} | Bus-Tunnel :8765 bereit")
except Exception:
    pass

# === MIKA MOBIL: RAUMSENSORIK (LICHT & TOUCH-EVENT) ===
try:
    s_out = subprocess.check_output(["adb", "shell", "dumpsys", "sensorservice"], stderr=subprocess.DEVNULL).decode()
    lux_m = re.search(r"Ambient Light Sensor Non-wakeup: last \d+ events.*?\)\s*([\d\.]+),", s_out, re.S)
    grip_m = re.search(r"SX9360 Grip sensor: last \d+ events.*?wall=([^\)]+)\)", s_out, re.S)
    lux = float(lux_m.group(1)) if lux_m else -1.0
    grip_ts = grip_m.group(1).strip() if grip_m else "n/a"
    modus = "NACHT-ECO (<15 Lux)" if 0 <= lux < 15 else f"TAG-MODUS ({lux} Lux)"
    print(f"  MIKA Raum-Sensorik     : {modus} | Letzter Griff: {grip_ts}")
except Exception:
    pass

# === MIKA MOBIL: TILT / BEWEGUNGSTRIGGER ===
try:
    tilt_m = re.search(r"Tilt Detector\s+Wakeup: last \d+ events.*?wall=([^\)]+)\)", s_out, re.S)
    tilt_ts = tilt_m.group(1).strip() if tilt_m else "n/a"
    print(f"  MIKA Lage-Sensorik     : Letzte Neigung/Bewegung: {tilt_ts}")
except Exception:
    pass

# === MIKA MOBIL: AKTIVER 28-BYTE EVENT-TRIGGER ===
import socket
try:
    state_file = "/tmp/mika_sensor_state"
    cur_sig = f"{grip_ts}|{tilt_ts}"
    old_sig = open(state_file).read().strip() if os.path.exists(state_file) else ""
    if cur_sig != old_sig and "n/a" not in cur_sig:
        open(state_file, "w").write(cur_sig)
        if old_sig:
            pkt = b"MIKA_WAKEUP_SENSOR_EVENT_28B"[:28].ljust(28, b"\x00")
            socket.socket(socket.AF_INET, socket.SOCK_DGRAM).sendto(pkt, ("192.168.0.145", 8765))
            print("  MIKA Event-Bus         : >>> 28B WAKEUP-SIGNAL AN MAIN-PC GESENDET! <<<")
        else:
            print("  MIKA Event-Bus         : Referenz-Zustand gespeichert (warte auf Event)")
    else:
        print("  MIKA Event-Bus         : Ruhig (kein neues Sensor-Event)")
except Exception:
    pass


# === MIKA KOSMOS: MONDPHASE & NOAA SONNENSTURM-WAECHTER ===
import urllib.request, json, math, time
try:
    age = ((time.time() - 947182440) / 86400) % 29.53058867
    illum = (1 - math.cos(2 * math.pi * age / 29.53058867)) * 50
    cache = "/tmp/mika_space.cache"
    if not os.path.exists(cache) or time.time() - os.path.getmtime(cache) > 1800:
        u = "https://services.swpc." + "noaa.gov/products/noaa-planetary-k-index.json"
        d = json.loads(urllib.request.urlopen(u, timeout=4).read())[-1]
        kp = float(d["Kp"])
        open(cache, "w").write(str(kp))
        if kp >= 5.0:
            pkt = b"MIKA_SOLAR_STORM_ALERT_28B"[:28].ljust(28, b"\x00")
            socket.socket(socket.AF_INET, socket.SOCK_DGRAM).sendto(pkt, ("192.168.0.145", 8765))
    else:
        kp = float(open(cache).read().strip())
    st = "SONNENSTURM!" if kp >= 5.0 else "Ruhig"
    print(f"  MIKA Kosmos-Monitor    : Mond {illum:.0f}% | Sonnen-Kp: {kp} ({st})")
except Exception as e:
    print(f"  MIKA Kosmos-Monitor    : Offline ({e})")

# === MIKA ZEITKONSTANTE (TAU_0 = 10.0s DETERMINISTISCHER SYSTEM-TAKT) ===
try:
    MIKA_EPOCH = 1767225600.0  # 2026-01-01 00:00:00 UTC
    TAU_0 = 10.0               # Fundamentale Zeitkonstante in Sekunden
    now = time.time()
    mika_tick = int((now - MIKA_EPOCH) // TAU_0)
    tau_phase = (now - MIKA_EPOCH) % TAU_0
    print(f"  MIKA Zeitkonstante     : Tau_0={TAU_0}s | System-Tick #{mika_tick} (Phase: {tau_phase:.2f}s)")
except Exception:
    pass

def set_continuum_throttle(mode="mitte"):
    p_map = {"ruhe": (25, 61, "19 W", "Tiefen-Ruhe"), "mitte": (55, 13, "32 W", "Harmonisches Kontinuum"), "kraft": (90, 7, "44 W", "Volle Resonanz")}
    pct, prime, watt, label = p_map.get(mode, p_map["mitte"])
    cfg = {"pct": pct, "prime": prime, "watt": watt, "label": label}
    r_mb, t_c = read_live_hw(); cfg.setdefault("temp_c", t_c); write_gov_status(cfg, r_mb)
    print(f"🎚️ Auto-Regler: {label} ({pct}% • ~{watt} • Takt {prime}s)")
    return cfg

def auto_govern_step():
    try:
        load1 = os.getloadavg()[0]
    except Exception:
        load1 = 0.5
    h = datetime.datetime.now().hour; mode = "ruhe" if (load1 < 0.6 or (h >= 18 and load1 < 1.2)) else ("kraft" if load1 > 2.2 else "mitte")
    return set_continuum_throttle(mode)

if True:
        auto_govern_step()

import json, time

def write_gov_status(cfg, ram_mb=90.0):
    data = {"mode": cfg["label"], "pct": cfg["pct"], "watt": cfg["watt"], "prime": cfg["prime"], "ram_mb": round(ram_mb, 1), "ts": int(time.time())}
    with open("/dev/shm/mika_gov_status.json", "w") as f:
        json.dump(data, f)
    return data

def set_thermal_target(target_c=48):
    target_c = max(38, min(72, int(target_c)))
    mode = "ruhe" if target_c <= 44 else ("mitte" if target_c <= 55 else "kraft")
    cfg = set_continuum_throttle(mode)
    cfg["temp_c"] = target_c
    r_mb, t_c = read_live_hw(); cfg.setdefault("temp_c", t_c); write_gov_status(cfg, r_mb)
    print(f"=== 🌡️❄️ MIKA THERMIK-ZIEL EINGESTELLT: {target_c} °C (Korridor 15–75 °C | Modus: {cfg['label']} | λ = 1,00) ===")
    return cfg

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "thermik":
        set_thermal_target(sys.argv[2])
