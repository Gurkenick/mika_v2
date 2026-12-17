import mika_power_channel
import mika_eco_power
import os, time, glob, subprocess

status_file = "/tmp/mika_agent_status.txt"

def write_status(msg):
    tmp = status_file + ".tmp"
    with open(tmp, "w") as f:
        f.write(msg)
    os.replace(tmp, status_file)

last_eco = 0
        mika_power_channel.sample_power_channel()
while True:
    try:
        if time.time() - last_eco > 15:
            mika_eco_power.apply_eco_limits(os.path.exists("/tmp/mika_gaming.lock"))
            last_eco = time.time()
        # Im Gaming-Modus selbststaendig schlafen
        if os.path.exists("/tmp/mika_gaming.lock"):
            write_status("OBS:IDLE")
            time.sleep(25)
            continue

        # Rein passives Beobachten ohne jeden Eingriff ins System
        veil = os.path.exists("/tmp/mika_privacy.lock")
        gate = open("/tmp/mika_active_gate.txt").read().strip() if os.path.exists("/tmp/mika_active_gate.txt") else "GATE:DIRECT"
        ram_profiles = len(glob.glob("/tmp/mika_anon_browser_*") + glob.glob("/tmp/mika_profile_*"))
        tor_up = subprocess.run(["systemctl", "is-active", "--quiet", "tor"]).returncode == 0

        tor_tag = "TOR:OK" if tor_up else "TOR:OFF"
        mode_tag = "VEIL" if veil else "OPEN"
        write_status(f"OBS:{mode_tag} | {tor_tag} | RAM:{ram_profiles}")

        mika_power_channel.sample_power_channel()
        time.sleep(6)
    except Exception:
        time.sleep(8)
