import os, psutil, subprocess

c = os.cpu_count() or 4
pins = f"{max(0, c-4)}-{c-1}"
for s in ["mika-wallpaper.service", "mika-agent-anonymus.service"]:
    subprocess.run(["systemctl", "--user", "set-property", s, f"AllowedCPUs={pins}"], check=False)

gpu = subprocess.getoutput("nvidia-smi --query-gpu=pstate,utilization.gpu,memory.used,power.draw --format=csv,noheader")
print(f"CPU ({c}T): {psutil.cpu_percent(0.5)}% (Load {os.getloadavg()[0]:.2f}) | Pins: [{pins}]")
print(f"RAM: {psutil.virtual_memory().percent}% | SSD: {psutil.disk_usage('/').percent}% | GPU: {gpu}")
