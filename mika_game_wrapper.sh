#!/usr/bin/env bash
export __GL_MaxFramesAllowed=1
export __GL_SYNC_TO_VBLANK=1
export VKD3D_CONFIG=no_upload_hvv
export __GL_SHADER_DISK_CACHE=1
export __GL_SHADER_DISK_CACHE_SIZE=4294967296
export __GL_SHADER_DISK_CACHE_SKIP_CLEANUP=1
export DXVK_ASYNC=1
touch /tmp/mika_gaming.lock
python3 /home/nick/mika_v2/mika_eco_power.py >/dev/null 2>&1
python3 /home/nick/mika_v2/mika_live_tuner.py >/dev/null 2>&1 &
echo "MIKA Gaming-Mode aktiv (Clean DXVK | GTX 980 Ti)" > /tmp/mika_status.txt

cleanup() {
    rm -f /tmp/mika_gaming.lock
    python3 /home/nick/mika_v2/mika_auto_learn.py >/dev/null 2>&1
    echo "Sync: Bereit" > /tmp/mika_status.txt
}
trap cleanup EXIT

mkdir -p ~/.config/MangoHud ~/mika_v2/game_logs ~/.cache/mika_dxvk ~/.cache/mika_nv_shaders
cat << MCONF > ~/.config/MangoHud/MangoHud.conf
fps
frametime
frame_timing=1
gpu_stats
gpu_temp
cpu_stats
cpu_temp
ram
vram
fps_limit=75
fps_limit_method=early
output_folder=/home/nick/mika_v2/game_logs
toggle_logging=F9
autostart_log=10
log_duration=30
MCONF

# 1. Sound-Glaettung (verhindert Wellen-Knacken)
export PULSE_LATENCY_MSEC=55
export PIPEWIRE_LATENCY="2048/48000"
export SDL_AUDIODRIVER=pulseaudio

# 2. Sauberes, stabilstes DXVK-Profil fuer GTX 980 Ti (ohne stoerende NVAPI-/FSR-Hacks)
export DXVK_STATE_CACHE=1
export DXVK_STATE_CACHE_PATH=/home/nick/.cache/mika_dxvk
export __GL_SHADER_DISK_CACHE=1
export __GL_SHADER_DISK_CACHE_PATH=/home/nick/.cache/mika_nv_shaders
export __GL_SHADER_DISK_CACHE_SKIP_CLEANUP=1
export __GL_THREADED_OPTIMIZATIONS=1
export __GL_YIELD=USLEEP

if command -v gamemoderun >/dev/null 2>&1 && command -v mangohud >/dev/null 2>&1; then
    exec gamemoderun mangohud "$@"
elif command -v mangohud >/dev/null 2>&1; then
    exec mangohud "$@"
else
    python3 /home/nick/mika_v2/mika_railgun_sync.py 0 >/dev/null 2>&1 &
RPID=$!
"$@"
kill $RPID 2>/dev/null
fi
