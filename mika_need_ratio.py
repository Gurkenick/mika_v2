import os, socket, subprocess, time
from mika_comms_hub import MikaBlackboardPubSub

def is_port_open(port):
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.4):
            return True
    except Exception:
        return False

def get_phone_need():
    try:
        raw = subprocess.check_output(["adb", "shell", "dumpsys", "battery"], stderr=subprocess.DEVNULL, encoding="utf-8", timeout=1.0)
        vals = dict((k.strip(), v.strip()) for l in raw.splitlines() if ":" in l for k, v in [l.split(":", 1)])
        soc = int(vals.get("level", 100))
        # Nötigkeit: hoch (1.0) solange Akku < 84%, sonst niedrig (0.1)
        need = 1.0 if soc < 84 else 0.1
        return True, need, f"Akku {soc}%"
    except Exception:
        return False, 0.0, "Offline"

def evaluate_activity_vs_need():
    hub = MikaBlackboardPubSub()
    phone_active, phone_need, phone_info = get_phone_need()
    gpu_w = float(subprocess.check_output(["nvidia-smi", "--query-gpu=power.draw", "--format=csv,noheader,nounits"], encoding="utf-8").strip())

    # (Kanal, Tätigkeit 0..1, Nötigkeit 0.1..1.0, Info)
    channels = [
        ("mika/system (Eco)",   1.0 if is_port_open(8765) else 0.0, 1.0 if gpu_w > 22.0 else 0.25, f"GPU {gpu_w}W"),
        ("mika/stiftung (Web)", 1.0 if is_port_open(8766) else 0.0, 0.80, "Ledger bereit"),
        ("mika/akku (ADB)",     1.0 if phone_active else 0.0,       phone_need, phone_info),
    ]

    print("=== MIKA TÄTIGKEIT / NÖTIGKEIT AUDIT (λ_Need = Tätigkeit / Nötigkeit) ===\n")
    report = []
    for name, act, need, info in channels:
        lam_need = round(act / max(0.1, need), 2)
        if act > 0 and need <= 0.25:
            action = "DROSSELN (Tätigkeit > Nötigkeit)"
        elif act == 0 and need >= 0.5:
            action = "AUFWECKEN (Bedarf ungedeckt!)"
        elif act == 0 and need < 0.5:
            action = "RUHE OK (0 Ballast)"
        else:
            action = "SYNCHRON (λ ≈ 1.0)"

        print(f"  {name:20s} | Tätig: {act:.1f} | Nötig: {need:.2f} | λ_Need={lam_need:4.2f} -> {action} [{info}]")
        report.append(f"{name.split(' ')[0]}:λ={lam_need}")

    hub.publish("NEED-AUDIT", "Tätigkeit/Nötigkeit", f"Ratio-Check: {' | '.join(report)}", explicit_topic="mika/system")

if __name__ == "__main__":
    evaluate_activity_vs_need()
