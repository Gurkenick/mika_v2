import os, subprocess

lvl = open("/tmp/mika_defcon_level").read().strip() if os.path.exists("/tmp/mika_defcon_level") else "0"
# Weiches Gleiten: Min=150W (0/3), Mitte=170W (1), Max=190W (2)
w_map = {"0": "150", "1": "170", "2": "190", "3": "150"}
g_map = {"0": "powersave", "1": "schedutil", "2": "performance", "3": "powersave"}
hz = "164.83" if lvl == "2" else "59.95"

subprocess.run(["sudo", "-n", "nvidia-smi", "-pm", "1"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
subprocess.run(["sudo", "-n", "nvidia-smi", "-pl", w_map.get(lvl, "150")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
subprocess.run(f"echo {g_map.get(lvl, 'powersave')} | sudo -n tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor >/dev/null 2>&1", shell=True)

env_x = os.environ.copy()
env_x["DISPLAY"] = ":0"
if hz not in subprocess.getoutput("DISPLAY=:0 xrandr --current | grep '\\*'"):
    subprocess.run(["xrandr", "--output", "DP-0", "--mode", "2560x1440", "--rate", hz], env=env_x, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


from mika_governor import set_continuum_throttle

def solar_sync_mode(pv_watt=180, load_watt=32):
    surplus = pv_watt - load_watt
    mode = "kraft" if surplus >= 120 else ("mitte" if surplus >= 0 else "ruhe")
    cfg = set_continuum_throttle(mode)
    print(f"=== ☀️🔋 MIKA SOLAR-SYNCHRONISATION (PV {pv_watt} W vs. Last {load_watt} W | Überschuss {surplus:+} W) ===")
    print(f"  • Gewähltes Profil : {cfg['label']} | Rest-Überschuss lädt LiFePO4/Na-Ion Speicher (λ = 1,00)")
    return surplus

if __name__ == "__main__":
    solar_sync_mode(180, 32)

POWER_TRANSISTOR_GUIDE = [
    ("GaN-Transistoren (Galliumnitrid)", "Ultraschnelles Schalten (< 50 W – 500 W)", "Kühle, winzige DC-DC-Wandler & Handy-Lader (> 96 % Wirkungsgrad)."),
    ("SiC-MOSFETs (Siliziumkarbid)", "Hohe Spannungen & Solar-MPPT", "Verlustarme Solar-Laderegler & Batteriewechselrichter im Dauerbetrieb."),
    ("Zero-Voltage-Switching (ZVS)", "Schalten im Spannungs-Nulldurchgang", "Minimiert Schaltwärme & Funkstörungen im Kontinuum (λ = 1,00).")
]

def show_power_electronics_guide():
    print("=== ⚡🔌 MIKA LEISTUNGSELEKTRONIK (GaN • SiC • ZVS-SCHALTUNG | λ = 1,00) ===")
    for dev, domain, gain in POWER_TRANSISTOR_GUIDE:
        print(f"  • {dev:32s} | {domain:36s} -> {gain}")

if __name__ == "__main__":
    show_power_electronics_guide()
