import os, time, subprocess

if os.path.exists("/tmp/mika_gaming.lock"):
    if subprocess.run(["pgrep", "-f", "proton|wine|Shipping"], capture_output=True).returncode != 0:
        os.remove("/tmp/mika_gaming.lock")

for f, d in [("/tmp/mika_weather.txt", "Wetter lädt..."), ("/tmp/mika_status.txt", "Sync: Bereit")]:
    if not os.path.exists(f):
        open(f, "w").write(d)

need_sync = (
    not os.path.exists("/tmp/mika_clouds.png")
    or time.time() - os.path.getmtime("/tmp/mika_clouds.png") > 1800
    or not os.path.exists("/tmp/mika_sun.jpg")
    or time.time() - os.path.getmtime("/tmp/mika_sun.jpg") > 1800
)

if need_sync and not os.path.exists("/tmp/mika_worker.lock") and not os.path.exists("/tmp/mika_gaming.lock"):
    subprocess.Popen(
        ["python3", "/home/nick/mika_v2/mika_bg_worker.py"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
