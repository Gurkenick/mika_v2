import subprocess
import sys
import urllib.request
import json
import os

def notify_mika(mode, ist, soll):
    try:
        data = json.dumps({"sensor": f"MIKA_PLAYER_{mode}", "ist": ist, "soll": soll}).encode("utf-8")
        req = urllib.request.Request(
            "http://localhost:8765/telemetry",
            data=data,
            headers={"Content-Type": "application/json"}
        )
        urllib.request.urlopen(req, timeout=0.5)
    except Exception:
        pass

def pick_file():
    try:
        out = subprocess.check_output(
            ["zenity", "--file-selection", "--title=MIKA Player - Video/Film auswählen"],
            encoding="utf-8"
        ).strip()
        return out
    except Exception:
        return None

def start_player(target=None):
    if not target:
        target = pick_file()
    if not target or not os.path.exists(target):
        print("Keine gültige Datei ausgewählt.")
        return

    name_low = target.lower()
    if "dvd" in name_low or name_low.endswith(".vob"):
        mode, expected_watt = "DVD", 35.0
    elif "bluray" in name_low or "bd" in name_low or name_low.endswith(".m2ts"):
        mode, expected_watt = "BLURAY", 55.0
    else:
        mode, expected_watt = "MEDIA", 45.0

    print(f"Starte MIKA-Player [{mode}] -> {os.path.basename(target)}")
    notify_mika(mode, expected_watt, expected_watt)

    cmd = [
        "mpv",
        "--hwdec=nvdec",
        "--vo=gpu",
        "--cache=yes",
        "--demuxer-max-bytes=50M",
        target
    ]
    subprocess.run(cmd)

    notify_mika(mode, 18.0, 18.0)
    print("MIKA-Player beendet -> Sparmodus wiederhergestellt.")

if __name__ == "__main__":
    start_player(sys.argv[1] if len(sys.argv) > 1 else None)
