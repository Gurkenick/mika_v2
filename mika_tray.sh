#!/bin/bash
LVL=$(cat /tmp/mika_defcon_level 2>/dev/null || echo "0")
GPU=$(nvidia-smi --query-gpu=power.draw --format=csv,noheader,nounits 2>/dev/null | xargs)
LAM=$(python3 -c "import sys; sys.path.append('/home/nick/mika_v2'); from mika_system_lambda import compute_global_lambda; print(compute_global_lambda()[0])" 2>/dev/null || echo "1.00")
SKY=$(grep -o '"cycles": [0-9]*' ~/mika_v2/mika_radar_memory.json 2>/dev/null | awk '{print $2}')
echo "🛡️ S${LVL} | ⚡ ${GPU}W | λ ${LAM} | 📡 #${SKY:-0}"
