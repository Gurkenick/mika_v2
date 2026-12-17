import time
import math
import json
import os

class MikaNeuralPredictor:
    def __init__(self, weights_file=os.path.expanduser("~/mika_v2/mika_neural_weights.json")):
        self.weights_file = weights_file
        # 2 Eingänge (CPU_LOAD, GPU_WATT) -> 4 versteckte Neuronen -> 1 Ausgang (erwartete GPU_TEMP)
        self.state = self._load_weights()

    def _load_weights(self):
        if os.path.exists(self.weights_file):
            try:
                with open(self.weights_file, "r") as f:
                    return json.load(f)
            except Exception:
                pass
        # Initiale Startgewichte (Baseline: ~35°C Grundtemperatur + Last-Faktor)
        return {
            "w_cpu": 3.5,
            "w_watt": 0.25,
            "bias": 32.0,
            "samples": 0
        }

    def save_weights(self):
        with open(self.weights_file, "w") as f:
            json.dump(self.state, f)

    def predict_gpu_temp(self, cpu_load, gpu_watt):
        # Vorhersage des Sollwerts aus aktuellen Last-Parametern
        pred = (cpu_load * self.state["w_cpu"]) + (gpu_watt * self.state["w_watt"]) + self.state["bias"]
        return round(max(30.0, min(90.0, pred)), 1)

    def train_step(self, cpu_load, gpu_watt, actual_temp, lr=0.0005):
        # Lernt nur bei plausiblen Werten (verhindert Vergiftung durch Sensor-Hänger!)
        pred = self.predict_gpu_temp(cpu_load, gpu_watt)
        error = actual_temp - pred
        if abs(error) < 15.0:  # Nur normale Drift lernen, keine Extrem-Ausreißer
            self.state["w_cpu"] += lr * error * cpu_load
            self.state["w_watt"] += lr * error * (gpu_watt / 10.0)
            self.state["bias"] += lr * error
            self.state["samples"] += 1
        return pred

import socket

def check_device_latency(ip, port=80, timeout=0.5):
    t0 = time.perf_counter()
    try:
        with socket.create_connection((ip, port), timeout=timeout):
            pass
        return round((time.perf_counter() - t0) * 1000, 1)
    except ConnectionRefusedError:
        # Gerät ist online & antwortet sofort (Port geschlossen, aber Host aktiv!)
        return round((time.perf_counter() - t0) * 1000, 1)
    except Exception:
        return 999.0  # Gerät offline / Timeout

import socket

def check_device_latency(ip, port=80, timeout=0.5):
    t0 = time.perf_counter()
    try:
        with socket.create_connection((ip, port), timeout=timeout):
            pass
        return round((time.perf_counter() - t0) * 1000, 1)
    except ConnectionRefusedError:
        # Gerät ist online & antwortet sofort (Port geschlossen, aber Host aktiv!)
        return round((time.perf_counter() - t0) * 1000, 1)
    except Exception:
        return 999.0  # Gerät offline / Timeout

import socket

def check_device_latency(ip, port=80, timeout=0.5):
    t0 = time.perf_counter()
    try:
        with socket.create_connection((ip, port), timeout=timeout):
            pass
        return round((time.perf_counter() - t0) * 1000, 1)
    except ConnectionRefusedError:
        # Gerät ist online & antwortet sofort (Port geschlossen, aber Host aktiv!)
        return round((time.perf_counter() - t0) * 1000, 1)
    except Exception:
        return 999.0  # Gerät offline / Timeout

_last_net = {"bytes": 0, "time": 0.0}

def get_net_mbps(iface="enp12s0"):
    global _last_net
    try:
        with open(f"/sys/class/net/{iface}/statistics/rx_bytes") as f:
            rx = int(f.read().strip())
        with open(f"/sys/class/net/{iface}/statistics/tx_bytes") as f:
            tx = int(f.read().strip())
        total = rx + tx
        now = time.perf_counter()
        if _last_net["time"] == 0.0:
            _last_net = {"bytes": total, "time": now}
            return 0.0
        dt = max(0.001, now - _last_net["time"])
        mbps = ((total - _last_net["bytes"]) * 8) / (dt * 1_000_000)
        _last_net = {"bytes": total, "time": now}
        return round(mbps, 2)
    except Exception:
        return 0.0
