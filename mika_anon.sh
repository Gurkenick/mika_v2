#!/bin/bash
wipe_traces() {
    # 1. Shell- & Python-Verlaeufe sicher ueberschreiben und leeren
    history -c 2>/dev/null
    for hf in ~/.bash_history ~/.python_history ~/.lesshst ~/.wget-hsts; do
        if [ -f "$hf" ]; then
            shred -u -n 2 -z "$hf" 2>/dev/null || rm -f "$hf"
        fi
    done
    # 2. Desktop-Spuren (zuletzt geoeffnete Dateien & Vorschaubilder) entfernen
    rm -rf ~/.local/share/recently-used.xbel ~/.cache/thumbnails/* /tmp/mika_*.log /tmp/mika_*.txt 2>/dev/null
    # 3. System-Logs im Journal auf Minimum kuerzen
    sudo journalctl --vacuum-time=1s >/dev/null 2>&1
}

case "$1" in
  on)
    touch /tmp/mika_privacy.lock
    sudo mkdir -p /etc/NetworkManager/conf.d
    printf "[device]\nwifi.scan-rand-mac-address=yes\n\n[connection]\nwifi.cloned-mac-address=random\nethernet.cloned-mac-address=random\n" | sudo tee /etc/NetworkManager/conf.d/00-mika-mac-random.conf >/dev/null
    sudo systemctl reload NetworkManager 2>/dev/null
    # Aktive Verbindung neu aufbauen, damit neue Zufalls-MAC sofort aktiv wird
    ACTIVE_CON=$(nmcli -t -f NAME connection show --active | head -n 1)
    if [ -n "$ACTIVE_CON" ]; then
        nmcli connection down "$ACTIVE_CON" >/dev/null 2>&1 && nmcli connection up "$ACTIVE_CON" >/dev/null 2>&1
    fi
    wipe_traces
    unset HISTFILE
    echo "[MIKA-ANON] AKTIV: Zufalls-MAC aktiv, Spuren verwischt, Daten-Schleier an."
    ;;
  wipe)
    wipe_traces
    echo "[MIKA-ANON] SPUREN VERWISCHT: Verläufe, Thumbnails, Recent-Files & Journal bereinigt."
    ;;
  off)
    rm -f /tmp/mika_privacy.lock
    sudo rm -f /etc/NetworkManager/conf.d/00-mika-mac-random.conf
    sudo systemctl reload NetworkManager 2>/dev/null
    ACTIVE_CON=$(nmcli -t -f NAME connection show --active | head -n 1)
    if [ -n "$ACTIVE_CON" ]; then
        nmcli connection down "$ACTIVE_CON" >/dev/null 2>&1 && nmcli connection up "$ACTIVE_CON" >/dev/null 2>&1
    fi
    echo "[MIKA-ANON] DEAKTIVIERT: Originale MAC & Standard-Modus aktiv."
    ;;
  status)
    [ -f /tmp/mika_privacy.lock ] && echo "Status: ANONYM-SCHLEIER AKTIV" || echo "Status: NORMAL"
    ip -brief link show
    ;;
  *)
    echo "Nutzung: mika_anon [on|wipe|off|status]"
    ;;
esac
