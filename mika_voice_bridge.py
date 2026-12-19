import hashlib, os, re, subprocess, time
from mika_short_lang import encode_msl

REPO_DIR = os.path.expanduser("~/mika_v2")
VOICE_PIN = "2026"  # Schutz-PIN für Schreib- und Push-Befehle

# Strenge Sicherheits-Sperrliste für Schrift & Sprache
FORBIDDEN_PATTERNS = [
    r"\brm\s+-rf\b", r"\bmkfs\b", r"\bdd\s+if=", r"\bshutdown\b",
    r"\breboot\b", r"\bpasswd\b", r"\bchmod\s+777\b", r"\bcurl\b.*\|.*sh"
]

def security_audit_text(text):
    clean = text.strip()
    if not clean:
        return False, "Leere Eingabe", ""
    # 1. Wake-Word-Prüfung ("MIKA" muss am Anfang stehen -> schützt vor Hintergrundgesprächen)
    if not re.match(r"^mika[\s,:.!-]+", clean, re.IGNORECASE):
        return False, "IGNORIERT (Kein Aktivierungswort 'MIKA' am Anfang -> Privatsphäre-Schutz)", ""

    command = re.sub(r"^mika[\s,:.!-]+", "", clean, count=1, flags=re.IGNORECASE).strip()

    # 2. Schutz vor gefährlichen Befehlen in Sprache oder Schrift
    for pat in FORBIDDEN_PATTERNS:
        if re.search(pat, command, re.IGNORECASE):
            return False, f"BLOCKIERT (Sicherheitsrichtlinie verletzt: Muster '{pat}')", ""

    return True, "FREIGEGEBEN", command

def route_voice_or_text(raw_input, confirm_pin=""):
    ok, status, cmd = security_audit_text(raw_input)
    if not ok:
        print(f"  [GATE] {status}")
        return

    low = cmd.lower()
    msl_tag = encode_msl("H", "G", hashlib.sha256(cmd.encode()).hexdigest()[:4].upper())
    print(f"  [GATE OK] Befehl: '{cmd}' | MSL-Siegel: {msl_tag}")

    # 1. Schnelle System-Direktbefehle (ohne PIN)
    if any(k in low for k in ("status", "prüfung", "watt", "kugel")):
        subprocess.run(["python3", os.path.join(REPO_DIR, "mika_need_ratio.py")])
    elif any(k in low for k in ("eco", "sparen", "schlaf", "ruhe")):
        subprocess.run(["bash", os.path.join(REPO_DIR, "mika_game_mode.sh"), "off"])
    elif any(k in low for k in ("spiel", "game", "leistung")):
        subprocess.run(["bash", os.path.join(REPO_DIR, "mika_game_mode.sh"), "on"])
    else:
        # 2. Code-Erstellung erfordert Sicherheits-PIN (2-Faktor-Schutz)
        if confirm_pin != VOICE_PIN:
            print(f"  [2FA-SCHUTZ] Code-Änderung erkannt -> Bitte Sicherheits-PIN angeben!")
            return
        print(f"  [2FA OK] Leite geprüften Coding-Auftrag an MIKA Direkt-Coder weiter...")
        from mika_talk_code import ask_local_mika, parse_and_apply
        reply = ask_local_mika(cmd)
        parse_and_apply(reply)

if __name__ == "__main__":
    print("=== MIKA SICHERE SPRACH- & SCHRIFT-SCHNITTSTELLE (OFFLINE) ===")
    print("Beispiele:")
    print("  - 'Hallo zusammen'                          -> wird ignoriert (kein Wake-Word)")
    print("  - 'MIKA, zeige den System-Status'           -> läuft direkt")
    print("  - 'MIKA, baue mir ein kleines Timer-Skript' -> verlangt PIN-Freigabe\n")

    # Automatischer Sicherheits-Selbsttest beim Start
    route_voice_or_text("Hallo Raum, wie geht es euch?")
    route_voice_or_text("MIKA, sudo rm -rf /")
    route_voice_or_text("MIKA, zeige den aktuellen Status")
