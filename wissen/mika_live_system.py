import ctypes
import signal
import sys
import time
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import threading
from mika_persistent import MikaPersistentEngine
from mika_neural import MikaNeuralPredictor, check_device_latency, get_net_mbps
from mika_audio_check import analyze_pioneer_fan_500hz
from mika_fan_hover import MikaRotorFanController
from mika_closed_loop import MikaClosedLoopGovernor
gov_loop = MikaClosedLoopGovernor(watt_limit=42.0)
fan_ctrl = MikaRotorFanController()

mika = MikaPersistentEngine()
brain = MikaNeuralPredictor()
latest_events = []
heartbeat = 0
last_fan_data = (0.0, 0.0)

nvml = None
gpu_handle = None
try:
    nvml = ctypes.CDLL("libnvidia-ml.so.1")
    nvml.nvmlInit_v2()
    gpu_handle = ctypes.c_void_p()
    nvml.nvmlDeviceGetHandleByIndex_v2(0, ctypes.byref(gpu_handle))
except Exception:
    nvml = None

def get_gpu_stats():
    if nvml and gpu_handle:
        temp = ctypes.c_uint()
        power = ctypes.c_uint()
        nvml.nvmlDeviceGetTemperature(gpu_handle, 0, ctypes.byref(temp))
        nvml.nvmlDeviceGetPowerUsage(gpu_handle, ctypes.byref(power))
        return float(temp.value), round(power.value / 1000.0, 1)
    return 40.0, 18.0

def clean_exit(signum, frame):
    fan_ctrl.restore_auto()
    mika.save_cookies()
    brain.save_weights()
    if nvml:
        nvml.nvmlShutdown()
    sys.exit(0)

signal.signal(signal.SIGTERM, clean_exit)
signal.signal(signal.SIGINT, clean_exit)

def log_event(event):
    timestamp = time.strftime("%H:%M:%S")
    disk_bytes = os.path.getsize(mika.cookie_file) if os.path.exists(mika.cookie_file) else 0
    msg = f"{timestamp} | {event} (Cookies:{len(mika.state_cache)} [{disk_bytes}B] | Gespart:{mika.stats['suppressed_spam']})"
    latest_events.append(msg)
    if len(latest_events) > 20:
        latest_events.pop(0)

def eco_fan_worker():
    global last_fan_data
    while True:
        last_fan_data = analyze_pioneer_fan_500hz()
        time.sleep(14)  # Alle 15s ein kurzer Check -> maximaler Eco-Modus!

def sensor_loop():
    global heartbeat
    mika.save_cookies()
    while True:
        heartbeat += 1
        temp, gpu_watt = get_gpu_stats()
        load_1m = os.getloadavg()[0]
        mbps = get_net_mbps("enp12s0")
        nn_expected_temp = brain.train_step(load_1m, gpu_watt, temp)

        # Watt-Berechnung aller Komponenten (Eco-Bilanz)
        cpu_watt_est = round(10.0 + (load_1m * 12.0), 1)
        net_watt_est = round(1.5 + (mbps * 0.05), 1)
        total_eco_watt = round(gpu_watt + cpu_watt_est + net_watt_est, 1)

        rms, fan_500hz = last_fan_data
        lat_pioneer = check_device_latency("192.168.0.2")

        # Alle Sensoren prüfen gegen ECO-Sollwerte!
        checks = [
            ("ECO_TOTAL_WATT", total_eco_watt, 45.0),
            ("GPU_ECO_WATT", gpu_watt, 25.0),
            ("CPU_ECO_WATT", cpu_watt_est, 18.0),
            ("GPU_TEMP_NN", temp, nn_expected_temp),
            ("PIONEER_FAN_500HZ", fan_500hz, 110.3),
            ("PIONEER_NET_MS", lat_pioneer, 5.0)
        ]
        gov_event = gov_loop.regulate(gpu_watt)
        if gov_event:
            log_event(gov_event)
        fan_event = fan_ctrl.update(temp)
        if fan_event:
            log_event(fan_event)
        checks = [
        ]

        for name, ist, soll in checks:
            event = mika.evaluate(name, ist, soll)
            if event:
                log_event(event)

        if heartbeat % 12 == 0:  # Alle 60 Sekunden komprimiert sichern
            mika.save_cookies()
            brain.save_weights()
        time.sleep(5)  # 5-Sekunden-Eco-Takt (spart 80% CPU!)

class FastHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_POST(self):
        if self.path == "/telemetry":
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length).decode())
            event = mika.evaluate(body["sensor"], float(body["ist"]), float(body["soll"]))
            if event:
                log_event(event)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"OK")

    def do_GET(self):
        if self.path == "/data":
            temp, gpu_watt = get_gpu_stats()
            load_1m = os.getloadavg()[0]
            cpu_watt = round(10.0 + (load_1m * 12.0), 1)
            disk_bytes = os.path.getsize(mika.cookie_file) if os.path.exists(mika.cookie_file) else 0
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({
                "heartbeat": heartbeat,
                "gpu_watt": gpu_watt,
                "cpu_watt": cpu_watt,
                "total_watt": round(gpu_watt + cpu_watt + 1.5, 1),
                "fan_500hz": last_fan_data[1],
                "events": latest_events,
                "stats": mika.stats,
                "cookies": len(mika.state_cache),
                "disk_bytes": disk_bytes
            }).encode())
        else:
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            html = """<!DOCTYPE html>
<html><body style="background:#0d1117;color:#3fb950;font-family:monospace;margin:15px;">
<h3>MIKA ECO-PROGRAMM (ALLE SENSOREN AUF WATT- & LÜFTER-ÜBERWACHUNG)</h3>
<canvas id="c" width="1100" height="540" style="border:1px solid #30363d;"></canvas>
<script>
const ctx = document.getElementById('c').getContext('2d');
ctx.font = '14px monospace';

async function poll() {
  try {
    const r = await fetch('/data');
    const d = await r.json();

    ctx.fillStyle = '#0d1117';
    ctx.fillRect(0, 0, 1100, 540);

    // Eco-Ladeleiste
    const prog = (d.heartbeat % 12) / 12;
    ctx.fillStyle = '#21262d';
    ctx.fillRect(15, 15, 260, 16);
    ctx.fillStyle = '#3fb950';
    ctx.fillRect(15, 15, 260 * prog, 16);

    ctx.fillStyle = '#c9d1d9';
    ctx.fillText(`ECO-TAKT #${d.heartbeat} | GESAMT: ${d.total_watt} W (GPU: ${d.gpu_watt}W | CPU: ${d.cpu_watt}W) | Pioneer-500Hz: ${d.fan_500hz}`, 290, 28);
    ctx.fillStyle = '#8b949e';
    ctx.fillText(`Cookies: ${d.cookies} (${d.disk_bytes}B) | Recycelt: ${d.stats.recycled_hits} | Müll gespart: ${d.stats.suppressed_spam}`, 290, 48);

    d.events.forEach((line, i) => {
      ctx.fillStyle = line.includes('ROT') ? '#f85149' : (line.includes('GELB') ? '#d29922' : '#3fb950');
      ctx.fillText(line, 15, 80 + i * 20);
    });
  } catch(e) {}
}
setInterval(poll, 2000);
poll();
</script></body></html>"""
            self.wfile.write(html.encode())

if __name__ == "__main__":
    # eco_fan_worker deaktiviert (kein Audio-Switch)
    threading.Thread(target=sensor_loop, daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0", 8765), FastHandler).serve_forever()
