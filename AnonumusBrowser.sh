#!/bin/bash
~/mika_v2/mika_persona.sh random >/dev/null 2>&1
PROF="/tmp/mika_anon_browser_$$"
mkdir -p "$PROF"
TZ_VAL=$(cut -d"|" -f2 /tmp/mika_active_persona.txt 2>/dev/null || echo "UTC")
CUR_GATE=$(cat /tmp/mika_active_gate.txt 2>/dev/null || echo "GATE:TOR-STRICT")

# Proxy-Flags setzen, wenn Tor- oder Hop-Gate aktiv ist (verhindert DNS-Leaks & funktioniert hinter Kill-Switch)
PROXY_FLAGS=""
if [[ "$CUR_GATE" == *"TOR"* ]]; then
    PROXY_FLAGS='--proxy-server=socks5://127.0.0.1:9050 --host-resolver-rules="MAP * ~NOTFOUND , EXCLUDE 127.0.0.1"'
elif [[ "$CUR_GATE" == *"HOP"* ]]; then
    PROXY_FLAGS='--proxy-server=socks5://127.0.0.1:1080 --host-resolver-rules="MAP * ~NOTFOUND , EXCLUDE 127.0.0.1"'
fi

# Anti-Fingerprinting & WebRTC-Leak-Schutz Flags
HARDEN_FLAGS="--incognito --no-first-run --disable-background-networking --disable-sync --disable-translate --metrics-recording-only --no-pings --force-webrtc-ip-handling-policy=disable_non_proxied_udp --window-size=1280,800 --process-per-site --renderer-process-limit=2 --disk-cache-size=1 --disable-gpu-shader-disk-cache --disable-features=MediaRouter,OptimizationHints,PreloadMediaEngagementData"

echo "[AnonumusBrowser] Starte gehärteten RAM-Browser ($CUR_GATE | TZ: $TZ_VAL)..."

if command -v flatpak >/dev/null && flatpak list | grep -q com.brave.Browser; then
    TZ="$TZ_VAL" nice -n 10 flatpak run com.brave.Browser --user-data-dir="$PROF" $HARDEN_FLAGS $PROXY_FLAGS >/dev/null 2>&1
elif command -v brave-browser >/dev/null; then
    TZ="$TZ_VAL" nice -n 10 brave-browser --user-data-dir="$PROF" $HARDEN_FLAGS $PROXY_FLAGS >/dev/null 2>&1
elif command -v chromium >/dev/null; then
    TZ="$TZ_VAL" nice -n 10 chromium --user-data-dir="$PROF" $HARDEN_FLAGS $PROXY_FLAGS >/dev/null 2>&1
elif command -v firefox >/dev/null; then
    # Firefox Anti-Fingerprinting & Tor-SOCKS5h user.js injizieren
    cat << 'FFEOF' > "$PROF/user.js"
user_pref("privacy.resistFingerprinting", true);
user_pref("media.peerconnection.enabled", false);
user_pref("network.proxy.socks_remote_dns", true);
user_pref("geo.enabled", false);
user_pref("webgl.disabled", true);
FFEOF
    if [[ "$CUR_GATE" == *"TOR"* ]]; then
        printf 'user_pref("network.proxy.type", 1);\nuser_pref("network.proxy.socks", "127.0.0.1");\nuser_pref("network.proxy.socks_port", 9050);\n' >> "$PROF/user.js"
    fi
    TZ="$TZ_VAL" nice -n 10 firefox --profile "$PROF" --private-window --no-remote >/dev/null 2>&1
fi

# Sofortige spurlose Vernichtung des RAM-Profils nach dem Schliessen des Fensters
rm -rf "$PROF"
echo "[AnonumusBrowser] Sitzung beendet -> RAM-Profil ($PROF) rückstandslos vernichtet."
