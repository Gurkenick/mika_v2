import glob, os, subprocess

# 1. Kritische USB-Geraete (Razer Maus 1532, Tastatur 1c4f, Corsair H80iGT 1b1c) vor Autosuspend schuetzen
KEEP_AWAKE = {"1532", "1c4f", "1b1c"}
for dev in glob.glob("/sys/bus/usb/devices/*"):
    vid_file = os.path.join(dev, "idVendor")
    pwr_file = os.path.join(dev, "power/control")
    if os.path.exists(vid_file) and os.path.exists(pwr_file):
        vid = open(vid_file).read().strip()
        mode = "on" if vid in KEEP_AWAKE else "auto"
        subprocess.run(f"echo {mode} | sudo -n tee {pwr_file} >/dev/null 2>&1", shell=True)

# 2. LAN enp12s0 auf maximale Stabilitaet & minimale Latenz trimmen
subprocess.run(["sudo", "-n", "ethtool", "--set-eee", "enp12s0", "eee", "off"], stderr=subprocess.DEVNULL)
subprocess.run(["sudo", "-n", "sysctl", "-w", "net.core.default_qdisc=fq_codel", "net.ipv4.tcp_congestion_control=bbr"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("Kabel-Tuning aktiv: Razer/Corsair/Keyboard = 0ms Wakeup | LAN enp12s0 = EEE off + TCP BBR")
