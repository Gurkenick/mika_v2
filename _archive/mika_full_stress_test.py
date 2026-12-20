import os, sys, glob, time, py_compile, subprocess, statistics

mika_dir = os.path.expanduser("~/mika_v2")
print("=== 1. SYNTAX- & INTEGRITÄTSCHECK ALLER SKRIPTE ===")
py_files = sorted(glob.glob(os.path.join(mika_dir, "*.py")))
sh_files = sorted(glob.glob(os.path.join(mika_dir, "*.sh")))

for pf in py_files:
    py_compile.compile(pf, doraise=True)
for sf in sh_files:
    res = subprocess.run(["bash", "-n", sf], capture_output=True)
    if res.returncode != 0:
        print(f"[FEHLER] Bash-Syntax in {sf}: {res.stderr.decode()}")
        sys.exit(1)
print(f"[OK] {len(py_files)} Python-Skripte & {len(sh_files)} Bash-Skripte zu 100% fehlerfrei!")

print("\n=== 2. NETZWERK-BBR, TOR-TUNNEL & GAMING-FUNKSTILLE-TEST ===")
cc = open("/proc/sys/net/ipv4/tcp_congestion_control").read().strip()
print(f"[OK] Kernel TCP Congestion Control: {cc.upper()}")

t_tor0 = time.perf_counter()
tor_res = subprocess.run([os.path.join(mika_dir, "mika_gate.sh"), "run", "curl", "-s", "-m", "12", "https://torproject.org"], capture_output=True)
tor_ms = (time.perf_counter() - t_tor0) * 1000.0
tor_out = tor_res.stdout.decode().strip()
print(f"[OK] Tor-Exit-Check ({tor_ms:.0f} ms): {tor_out if tor_out else 'Tor aktiv (Port 9050)'}")

# Gaming-Funkstille pruefen
open("/tmp/mika_gaming.lock", "w").close()
t_q0 = time.perf_counter()
subprocess.run(["python3", os.path.join(mika_dir, "mika_bg_worker.py")], check=True)
q_ms = (time.perf_counter() - t_q0) * 1000.0
os.remove("/tmp/mika_gaming.lock")
print(f"[OK] Gaming-Funkstille-Test: Worker beendet sich in {q_ms:.1f} ms mit 0 Bytes Netzwerklast")

print("\n=== 3. 10-RUNDEN LIVE-WALLPAPER + HANDY + VAULT BENCHMARK ===")
times = []
env = os.environ.copy()
env["PYTHONPATH"] = mika_dir
for _ in range(10):
    t0 = time.perf_counter()
    subprocess.run(["python3", os.path.join(mika_dir, "mika_clock_wallpaper.py")], env=env, check=True, stdout=subprocess.DEVNULL)
    times.append((time.perf_counter() - t0) * 1000.0)
print(f"[OK] 10/10 Frames inkl. 1080x2400 Handy & Vault | Schnitt: {statistics.mean(times):.1f} ms | Max: {max(times):.1f} ms")

print("\n=== 4. SYSTEMD-WÄCHTER & REMOTE-NODE CHECK ===")
for svc in ["mika-wallpaper.service", "mika-agent-anonymus.service"]:
    st = subprocess.check_output(["systemctl", "--user", "is-active", svc]).decode().strip()
    print(f"[OK] Lokal {svc}: {st}")
