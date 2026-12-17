import datetime, fcntl, os, psutil, subprocess, sys, time
_f = open("/tmp/mika_immune_guard.lock", "w")
try: fcntl.flock(_f, fcntl.LOCK_EX | fcntl.LOCK_NB)
except IOError: sys.exit(0)

LOCK, STATE, LOG = "/tmp/mika_gaming.lock", "/tmp/mika_defcon_level", "/tmp/mika_immune.log"
last, cd = -1, 0
def run(c): subprocess.run(c, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def log(m): open(LOG, "a").write(f"[{datetime.datetime.now():%H:%M:%S}] {m}\n")
while True:
    l1, ram = os.getloadavg()[0], psutil.virtual_memory().percent
    gp = any(k in subprocess.getoutput("ps -eo args") for k in ("steamapps/common", "wine64-preloader", "gamescope"))
    conns = len(psutil.net_connections(kind="inet"))
    if l1 > 12.0 or ram > 92.0 or conns > 400: lvl, cd, why = 3, 6, f"NOTBREMSE (Load={l1:.1f}, Sockets={conns})"
    elif gp: lvl, cd, why = 2, 4, "GAMING + LOW-LATENCY PORTS"
    elif cd > 0: cd -= 1; lvl, why = last, "NACHLAUF"
    elif l1 > 4.0 or ram > 80.0: lvl, why = 1, "VIDEO-DEC / MITTE"
    else: lvl, why = 0, f"RUHE (Sockets={conns}, Load={l1:.1f})"
    if lvl != last:
        open(STATE, "w").write(str(lvl))
        log(f"STUFE {last} -> {lvl} | {why} | Offene Ports: {len([c for c in psutil.net_connections() if c.status=='LISTEN'])}")
        if lvl == 2:
            open(LOCK, "w").close()
            run(["sudo", "-n", "sysctl", "-w", "net.ipv4.tcp_low_latency=1", "net.core.default_qdisc=fq_codel"])
        else:
            if os.path.exists(LOCK): os.remove(LOCK)
            run(["sudo", "-n", "sysctl", "-w", "net.ipv4.tcp_low_latency=0"])
        if lvl == 3: run(["pkill", "-f", "mika_clock_wallpaper.py"])
        run(["python3", "/home/nick/mika_v2/mika_eco_power.py"])
        last = lvl
    time.sleep(5)
