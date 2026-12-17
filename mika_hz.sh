#!/bin/bash
HZ=${1:-60}
nvidia-settings --assign CurrentMetaMode="DPY-3: 2560x1440_${HZ} @2560x1440 +0+0 {ViewPortIn=2560x1440, ViewPortOut=2560x1440+0+0, ForceFullCompositionPipeline=On}" >/dev/null 2>&1
echo "Monitor DPY-3 auf ${HZ} Hz gesetzt."
