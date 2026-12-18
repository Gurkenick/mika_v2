import os
import socket
import subprocess
import time

NODES = {
    "Gurkenick (GPU-Knoten)": {"ip": "127.0.0.1", "role": "GPU_3D_COMPUTE", "watt_idle": 18.0},
    "Mika (Daemon-Knoten)":   {"ip": "mika.local", "role": "WEB_LEDGER_COMMS", "watt_idle": 22.0},
    "Samsung (ARM-Sensor)":   {"ip": "adb-usb",    "role": "LOW_POWER_TELEMETRY", "watt_idle": 1.5}
}

def get_local_load():
    load_1m = os.getloadavg()[0]
    try:
        gpu_w = float(subprocess.check_output(
            ["nvidia-smi", "--query-gpu=power.draw", "--format=csv,noheader,nounits"],
            stderr=subprocess.DEVNULL, encoding="utf-8"
        ).strip())
    except Exception:
        gpu_w = 20.0
    return round(load_1m, 2), round(gpu_w, 1)

def check_adb_node():
    try:
        out = subprocess.check_output(["adb", "devices"], stderr=subprocess.DEVNULL, encoding="utf-8").splitlines()[1:]
        return any("device" in line for line in out)
    except Exception:
        return False

def dispatch_task(task_type):
    load_1m, gpu_w = get_local_load()
    lam_local = round((load_1m / 4.0) * 0.5 + (gpu_w / 65.0) * 0.5, 3)
    phone_ok = check_adb_node()

    print("=== MIKA CLUSTER-LASTVERTEILER (MULTI-NODE LAMBDA) ===")
    print(f"Knoten Gurkenick : CPU-Load={load_1m} | GPU={gpu_w}W | Last-Index λ={lam_local}")
    print(f"Knoten Samsung   : {'ONLINE (ARM Ultra-Low-Power 1.5W)' if phone_ok else 'OFFLINE'}")

    # Intelligente Zuweisung nach Aufgaben-Typ & aktueller Auslastung
    if task_type == "3D_PHYSIC":
        target = "Gurkenick (GTX 980 Ti)" if gpu_w < 90.0 else "Warteschlange (GPU ausgelastet)"
    elif task_type == "WEB_ARCHIVE":
        target = "Mika (Daemon-Knoten)" if lam_local > 0.65 else "Gurkenick (Lokal im P8-Modus)"
    else:
        target = "Samsung (ARM-Sensor)" if phone_ok else "Gurkenick (Eco-Takt)"

    print(f"Aufgabe '{task_type}' -> Zugewiesen an: {target}")

if __name__ == "__main__":
    dispatch_task("3D_PHYSIC")
    dispatch_task("WEB_ARCHIVE")
    dispatch_task("TELEMETRY")
