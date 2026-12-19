#!/bin/bash
if [ "$1" = "on" ]; then
    echo "=== MIKA GAME-MODUS AKTIVIEREN (220W TDP | 120Hz | Low-Latency) ==="
    sudo nvidia-smi -pl 220 >/dev/null 2>&1
    nvidia-settings -a "[gpu:0]/GPUPowerMizerMode=1" --assign "CurrentMetaMode=DPY-3: 2560x1440_120 @2560x1440 +0+0 {ViewPortIn=2560x1440, ViewPortOut=2560x1440+0+0}" >/dev/null 2>&1
    echo "Bereit zum Spielen! (Tipp: Im Spiel FPS auf 117 oder 60 begrenzen -> spart ~40% GPU-Last)"
else
    echo "=== MIKA ECO-MODUS WIEDERHERSTELLEN (150W TDP | 60Hz | P8) ==="
    sudo nvidia-smi -pl 150 >/dev/null 2>&1
    /home/nick/mika_v2/mika_hz.sh 60 >/dev/null 2>&1
    echo "Zurück im Eco-Schlaf (~19 W)."
fi
