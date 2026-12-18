#!/bin/bash
echo "=== MIKA GESAMT-LEISTUNGSSENKUNG (CPU + GPU + MONITOR) ==="

# 1. Monitor & GPU in den 60Hz / P8-Tiefschlaf (16W) schalten
/home/nick/mika_v2/mika_hz.sh 60

# 2. CPU-Governor auf 'powersave' setzen (senkt CPU-Watt im Leerlauf deutlich)
if command -v cpupower >/dev/null 2>&1; then
    sudo cpupower frequency-set -g powersave >/dev/null 2>&1
else
    for gov in /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor; do
        echo "powersave" | sudo tee "$gov" >/dev/null 2>&1
    done
fi

# 3. GPU-TDP-Deckel auf 150W setzen (kappt Lastspitzen der GTX 980 Ti)
sudo nvidia-smi -pl 150 >/dev/null 2>&1

# 4. Aktuelle Bilanz prüfen
echo -n "CPU-Governor : " && cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>/dev/null
nvidia-smi --query-gpu=power.draw,power.limit,pstate,temperature.gpu --format=csv
