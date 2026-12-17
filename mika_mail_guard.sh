#!/bin/bash
GATE_FILE="/tmp/mika_active_gate.txt"
PERSONA_FILE="/tmp/mika_active_persona.txt"

CUR_GATE=$(cat "$GATE_FILE" 2>/dev/null || echo "GATE:DIRECT")

# 1. Sicherheits-Check: Niemals Google/Thunderbird ueber Tor oder fremde Persona starten!
if [ "$CUR_GATE" != "GATE:DIRECT" ] || [ -f "$PERSONA_FILE" ]; then
    echo "=================================================================="
    echo "[MIKA-MAIL-GUARD] BLOCKIERT! Sicherheits-Trennlinie aktiv."
    echo "Aktueller Zustand: $CUR_GATE | Persona: $(cat "$PERSONA_FILE" 2>/dev/null || echo 'keine')"
    echo "-> Google-Konten duerfen zur Vermeidung von Kontosperren & IP-Leaks"
    echo "   nur im sauberen Direkt-Modus gestartet werden."
    echo "-> Bitte zuerst ausfuehren:  mika_persona reset && mika_gate direct"
    echo "=================================================================="
    exit 1
fi

# 2. Thunderbird im sauberen Direkt-Modus starten (ohne Tor-Env-Variablen)
echo "[MIKA-MAIL-GUARD] Sicherheits-Check OK (DIRECT-Pfad, Original-Identität)."
echo "-> Starte isolierten Mail-Client..."
env -u ALL_PROXY -u HTTPS_PROXY -u HTTP_PROXY thunderbird >/dev/null 2>&1 &
