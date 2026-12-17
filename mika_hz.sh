#!/bin/bash
HZ=${1:-60}
if [ "$HZ" -eq 60 ]; then
    nvidia-settings -a "[gpu:0]/GPUPowerMizerMode=0" --assign CurrentMetaMode="DPY-3: 2560x1440_60 @2560x1440 +0+0 {ViewPortIn=2560x1440, ViewPortOut=2560x1440+0+0}" >/dev/null 2>&1
else
    nvidia-settings -a "[gpu:0]/GPUPowerMizerMode=1" --assign CurrentMetaMode="DPY-3: 2560x1440_120 @2560x1440 +0+0 {ViewPortIn=2560x1440, ViewPortOut=2560x1440+0+0, ForceFullCompositionPipeline=On}" >/dev/null 2>&1
fi
echo "Monitor-Logik auf ${HZ} Hz gestellt."
