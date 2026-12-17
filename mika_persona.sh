#!/bin/bash
PERSONA_FILE="/tmp/mika_active_persona.txt"

case "$1" in
  alpha|ghost|nomad|phantom|random)
    case "$1" in
      alpha)   P_NAME="ALPHA-UTC";   P_TZ="UTC";              P_HOST="node-alpha-01";  P_UA="Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0" ;;
      ghost)   P_NAME="GHOST-US";    P_TZ="America/New_York"; P_HOST="ubuntu-ws-42";   P_UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36" ;;
      nomad)   P_NAME="NOMAD-JP";    P_TZ="Asia/Tokyo";       P_HOST="debian-srv-09";  P_UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 14_7) AppleWebKit/605.1.15 Safari/605.1.15" ;;
      phantom) P_NAME="PHANTOM-UK";  P_TZ="Europe/London";    P_HOST="mint-box-17";    P_UA="Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:132.0) Gecko/20100101 Firefox/132.0" ;;
      random)
        LIST=("alpha" "ghost" "nomad" "phantom")
        exec "$0" "${LIST[$RANDOM % ${#LIST[@]}]}"
        ;;
    esac

    # 1. Alte Spuren verwischen & Tarn-Schleier aktivieren
    ~/mika_v2/mika_anon.sh wipe >/dev/null 2>&1
    touch /tmp/mika_privacy.lock

    # 2. Neue Zufalls-MAC + neutralen Hostnamen setzen
    sudo hostnamectl set-hostname "$P_HOST" 2>/dev/null
    sudo mkdir -p /etc/NetworkManager/conf.d
    printf "[device]\nwifi.scan-rand-mac-address=yes\n\n[connection]\nwifi.cloned-mac-address=random\nethernet.cloned-mac-address=random\n" | sudo tee /etc/NetworkManager/conf.d/00-mika-mac-random.conf >/dev/null
    sudo systemctl reload NetworkManager 2>/dev/null
    ACTIVE_CON=$(nmcli -t -f NAME connection show --active | head -n 1)
    if [ -n "$ACTIVE_CON" ]; then
        nmcli connection down "$ACTIVE_CON" >/dev/null 2>&1 && nmcli connection up "$ACTIVE_CON" >/dev/null 2>&1
    fi

    # 3. Persona-Daten im RAM speichern & isoliertes RAM-Browser-Profil vorbereiten
    mkdir -p "/tmp/mika_profile_${1}"
    printf "%s|%s|%s\n" "$P_NAME" "$P_TZ" "$P_HOST" > "$PERSONA_FILE"
    NEW_MAC=$(ip -brief link show | awk '$1 != "lo" && /UP/ {print $3; exit}')
    echo "[MIKA-PERSONA] Identität gewechselt -> $P_NAME | Host: $P_HOST | TZ: $P_TZ | MAC: $NEW_MAC"
    ;;
  project)
    # Konstante, getrennte Entwickler-Identitaet fuer Reddit, GitHub & Projekt-Mail
    PROF="$HOME/.mika_project_profile"
    mkdir -p "$PROF"
    printf "PROJECT-DEV|Europe/Berlin|mika-dev-node\n" > "$PERSONA_FILE"
    if command -v flatpak >/dev/null && flatpak list | grep -q com.brave.Browser; then
        nohup flatpak run com.brave.Browser --user-data-dir="$PROF" --no-first-run >/dev/null 2>&1 &
    elif command -v firefox >/dev/null; then
        nohup firefox --profile "$PROF" --no-remote >/dev/null 2>&1 &
    fi
    echo "[MIKA-PERSONA] Projekt-Identität gestartet (Isoliertes Profil: ~/.mika_project_profile)"
    echo "-> Hier kannst du sicher Reddit, Projekt-Mail und GitHub verwalten, getrennt vom Haupt-Konto."
    ;;
  browser)
    # Startet einen komplett isolierten Browser im RAM für die aktuelle Persona
    CUR=$(cut -d'|' -f1 "$PERSONA_FILE" 2>/dev/null || echo "GHOST-US")
    TZ_VAL=$(cut -d'|' -f2 "$PERSONA_FILE" 2>/dev/null || echo "UTC")
    PROF="/tmp/mika_profile_${CUR}"
    mkdir -p "$PROF"
    if command -v flatpak >/dev/null && flatpak list | grep -q com.brave.Browser; then
        TZ="$TZ_VAL" nohup flatpak run com.brave.Browser --user-data-dir="$PROF" --incognito --no-first-run >/dev/null 2>&1 &
    elif command -v firefox >/dev/null; then
        TZ="$TZ_VAL" nohup firefox --profile "$PROF" --private-window --no-remote >/dev/null 2>&1 &
    fi
    echo "[MIKA-PERSONA] Isolierter RAM-Browser gestartet ($CUR | Zeitzone: $TZ_VAL)"
    ;;
  reset)
    rm -rf /tmp/mika_profile_* "$PERSONA_FILE"
    sudo hostnamectl set-hostname "Gurkenick" 2>/dev/null
    ~/mika_v2/mika_anon.sh off
    echo "[MIKA-PERSONA] Alle RAM-Profile gelöscht & Original-System wiederhergestellt."
    ;;
  status)
    if [ -f "$PERSONA_FILE" ]; then
        echo "Aktive Persona: $(cat "$PERSONA_FILE") | MAC: $(ip -brief link show | awk '$1 != "lo" && /UP/ {print $3; exit}')"
    else
        echo "Keine Persona aktiv (Original-System)"
    fi
    ;;
  *)
    echo "Nutzung: mika_persona [project|alpha|ghost|nomad|phantom|random|browser|status|reset]"
    ;;
esac
