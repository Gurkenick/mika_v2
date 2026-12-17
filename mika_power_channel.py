import os, json, time, subprocess

CHANNEL_FILE = "/tmp/mika_ch_power.json"
STATUS_TXT = "/tmp/mika_ch_power.txt"

def sample_power_channel():
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=power.draw,power.limit,clocks.gr,temperature.gpu,utilization.gpu", "--format=csv,noheader,nounits"],
            timeout=0.8
        ).decode().strip().split(",")
        draw = float(out[0])
        limit = float(out[1])
        clock = int(float(out[2]))
        temp = int(float(out[3]))
        util = int(float(out[4]))
    except Exception:
        draw, limit, clock, temp, util = 65.0, 150.0, 810, 65, 5

    # Effizienz-Index & Last-Zustand berechnen
    headroom_w = max(0.0, limit - draw)
    mode = "GAME-RAILGUN" if os.path.exists("/tmp/mika_gaming.lock") else "ECO-STREAM"
    payload = {
        "ts": int(time.time()),
        "channel": "CH:POWER",
        "mode": mode,
        "watt": round(draw, 1),
        "limit_w": int(limit),
        "headroom_w": round(headroom_w, 1),
        "clock_mhz": clock,
        "temp_c": temp,
        "util_pct": util
    }

    tmp_j = CHANNEL_FILE + ".tmp"
    with open(tmp_j, "w") as f:
        json.dump(payload, f)
    os.replace(tmp_j, CHANNEL_FILE)

    tmp_t = STATUS_TXT + ".tmp"
    with open(tmp_t, "w") as f:
        f.write(f"PWR:{draw:.0f}/{int(limit)}W ({temp}°C | +{headroom_w:.0f}W frei)")
    os.replace(tmp_t, STATUS_TXT)
    return payload

if __name__ == "__main__":
    data = sample_power_channel()
    print(f"[CH:POWER] {data['mode']} | {data['watt']} W / {data['limit_w']} W | Reserve: +{data['headroom_w']} W | {data['clock_mhz']} MHz | {data['temp_c']}°C")
