#!/bin/bash
GATE_FILE="/tmp/mika_active_gate.txt"

case "$1" in
  direct)
    pkill -f "ssh -D 1080" 2>/dev/null
    sudo ufw --force reset >/dev/null 2>&1
    sudo ufw default allow outgoing >/dev/null 2>&1
    sudo ufw default deny incoming >/dev/null 2>&1
    sudo ufw allow from 192.168.0.0/24 >/dev/null 2>&1
    sudo ufw --force enable >/dev/null 2>&1
    echo "GATE:DIRECT" > "$GATE_FILE"
    echo "[MIKA-GATE] Weg 1 (DIRECT): Freier Direkt-Pfad aktiv."
    ;;
  strict)
    # Hoechste Stufe: Firewall erlaubt ausgehend NUR Tor-Daemon & lokales Heimnetz (0 IP-Leaks!)
    pkill -f "ssh -D 1080" 2>/dev/null
    sudo systemctl start tor
    TOR_UID=$(id -u debian-tor 2>/dev/null || id -u tor 2>/dev/null)
    sudo ufw --force reset >/dev/null 2>&1
    sudo ufw default deny outgoing >/dev/null 2>&1
    sudo ufw default deny incoming >/dev/null 2>&1
    sudo ufw allow out to 192.168.0.0/24 >/dev/null 2>&1
    sudo ufw allow in from 192.168.0.0/24 >/dev/null 2>&1
    if [ -n "$TOR_UID" ]; then
        sudo iptables -A OUTPUT -m owner --uid-owner "$TOR_UID" -j ACCEPT
    fi
    sudo iptables -A OUTPUT -o lo -j ACCEPT
    sudo ufw --force enable >/dev/null 2>&1
    echo "GATE:TOR-STRICT" > "$GATE_FILE"
    echo "[MIKA-GATE] STRICT-SHIELD AKTIV: Nur Tor-Netzwerk & Heimnetz erlaubt (Kill-Switch aktiv)."
    ;;
  tor)
    pkill -f "ssh -D 1080" 2>/dev/null
    sudo systemctl start tor
    echo "GATE:TOR-ONION" > "$GATE_FILE"
    echo "[MIKA-GATE] Weg 2 (TOR-ONION): SOCKS5-Tor auf 127.0.0.1:9050 aktiv."
    echo "-> Nutze 'mika_gate run <befehl>' um Programme durch diesen Weg zu schicken."
    ;;
  hop)
    # Verschluesselter SOCKS5-Sprung ueber deinen Server 192.168.0.145
    pkill -f "ssh -D 1080" 2>/dev/null
    nohup ssh -N -D 127.0.0.1:1080 -o ServerAliveInterval=30 gurkenick@192.168.0.145 >/dev/null 2>&1 &
    echo "GATE:SERVER-HOP" > "$GATE_FILE"
    echo "[MIKA-GATE] Weg 3 (SERVER-HOP): SOCKS5-Bridge auf 127.0.0.1:1080 aktiv."
    ;;
  airgap)
    # Not-Aus: Nur lokales Heimnetz erlaubt, Internet komplett gesperrt
    pkill -f "ssh -D 1080" 2>/dev/null
    sudo ufw --force reset >/dev/null 2>&1
    sudo ufw default deny outgoing >/dev/null 2>&1
    sudo ufw default deny incoming >/dev/null 2>&1
    sudo ufw allow out to 192.168.0.0/24 >/dev/null 2>&1
    sudo ufw allow in from 192.168.0.0/24 >/dev/null 2>&1
    sudo ufw --force enable >/dev/null 2>&1
    echo "GATE:AIRGAP-LOCK" > "$GATE_FILE"
    echo "[MIKA-GATE] Weg 4 (AIRGAP): Internet gesperrt, nur Heimnetz (192.168.0.x) offen."
    ;;
  run)
    shift
    CUR_GATE=$(cat "$GATE_FILE" 2>/dev/null || echo "GATE:DIRECT")
    case "$CUR_GATE" in
      GATE:TOR-ONION|GATE:TOR-STRICT)
        torsocks "$@"
        ;;
      GATE:SERVER-HOP)
        ALL_PROXY="socks5h://127.0.0.1:1080" HTTPS_PROXY="socks5h://127.0.0.1:1080" "$@"
        ;;
      *)
        "$@"
        ;;
    esac
    ;;
  status)
    CUR_GATE=$(cat "$GATE_FILE" 2>/dev/null || echo "GATE:DIRECT")
    echo "Aktiver Durchgang: $CUR_GATE"
    ss -tlnp 2>/dev/null | grep -E "9050|1080" || echo "Keine lokalen SOCKS-Tunnels offen"
    ;;
  *)
    echo "Nutzung: mika_gate [direct|tor|hop|airgap|run <befehl>|status]"
    ;;
esac
