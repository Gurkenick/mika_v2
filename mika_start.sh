#!/usr/bin/env bash
cd ~/mika_v2 || exit 1
pkill -f "mika_house.py|mika_unified_server.py|mika_lan_bridge.py|mika_research_daemon.py" 2>/dev/null || true
sleep 1

nohup python3 ~/mika_v2/mika_lan_bridge.py >/dev/null 2>&1 &
nohup python3 ~/mika_v2/mika_unified_server.py >/dev/null 2>&1 &
nohup python3 ~/mika_v2/mika_research_daemon.py --daemon >/dev/null 2>&1 &
nohup python3 ~/mika_v2/mika_house.py >/dev/null 2>&1 &
sleep 1

echo "=== 🏠✨ MIKA-SYSTEM GESTARTET (λ = 1,00 • ALLE KANÄLE BEREIT) ==="
echo "  • MIKA-Haus Zentrale : http://127.0.0.1:8772"
echo "  • Schwingender Kreis : http://127.0.0.1:8779"
echo "  • LAN & Trikorder    : http://192.168.0"
