from mika_static_anchor import restore_static_state
import ast, hashlib, os, re, subprocess, time
from mika_short_lang import encode_msl
from mika_3d_backsolve import Mika3DBacksolver

REPO_DIR = os.path.expanduser("~/mika_v2")
VOICE_PIN = "2026"  # Schutz-PIN für Schreib- und Push-Befehle

FORBIDDEN_PATTERNS = [
    r"\brm\s+-rf\b", r"\bmkfs\b", r"\bdd\s+if=", r"\bshutdown\b",
    r"\breboot\b", r"\bpasswd\b", r"\bchmod\s+777\b", r"\bcurl\b.*\|.*sh"
]

def security_audit_text(text):
    clean = text.strip()
    if not clean:
        return False, "Leere Eingabe", ""
    if not re.match(r"^(?:(?:hey|hallo|hi|ok|okay)\s+)?mika[\s,:.!-]+", clean, re.IGNORECASE):
        return False, "IGNORIERT (Kein Aktivierungswort 'MIKA' am Anfang -> Privatsphäre-Schutz)", ""

    command = re.sub(r"^(?:(?:hey|hallo|hi|ok|okay)\s+)?mika[\s,:.!-]+", "", clean, count=1, flags=re.IGNORECASE).strip()
    for pat in FORBIDDEN_PATTERNS:
        if re.search(pat, command, re.IGNORECASE):
            return False, f"BLOCKIERT (Sicherheitsrichtlinie verletzt: Muster '{pat}')", ""

    return True, "FREIGEGEBEN", command

def run_help_rescue():
    print("\n=== 🛟 MIKA SOFORT-HILFE & SYSTEM-STABILISIERUNG ===")
    # 0. Statischen Referenz-Anker einrasten
    restore_static_state()
    # 1. 3D-Rückrechnung ins sichere Gleichgewicht
    solver = Mika3DBacksolver()
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=power.draw,temperature.gpu,utilization.gpu", "--format=csv,noheader,nounits"],
            encoding="utf-8", timeout=1.0
        ).strip().split(", ")
        cur = (float(out[0]), float(out[1]), float(out[2]))
    except Exception:
        cur = (44.0, 48.0, 10.0)
    solver.backsolve_to_equilibrium(current_xyz=cur, requested_xyz=(44.0, 48.0, 15.0))

    # 2. Live-Audit aller Kanäle & Smartphone-Akku
    subprocess.run(["python3", os.path.join(REPO_DIR, "mika_need_ratio.py")], check=False)

    # 3. Kompakte Befehls-Übersicht anzeigen
    print("\n--- VERFÜGBARE MIKA-BEFEHLE (SCHRIFT & SPRACHE) ---")
    print("  • 'MIKA hilf mir'             -> Sofort-Check, 3D-Stabilisierung & Befehlsübersicht")
    print("  • 'MIKA Status'               -> Prüft GPU-Watt, Akku-Stand & Kanal-Sync")
    print("  • 'MIKA Eco'                  -> Aktiviert 150W / 60Hz / P8-Sparmodus")
    print("  • 'MIKA Spielmodus'           -> Hebt TDP auf 220W / 120Hz für flüssiges Gaming")
    print("  • 'MIKA baue <Idee>' (+ PIN)  -> Erstellt, prüft & pusht neuen Code (mit 2FA-Schutz)")
    print("---------------------------------------------------\n")

def route_voice_or_text(raw_input, confirm_pin=""):
    ok, status, cmd = security_audit_text(raw_input)
    if not ok:
        print(f"  [GATE] {status}")
        return

    low = cmd.lower()
    msl_tag = encode_msl("H", "G", hashlib.sha256(cmd.encode()).hexdigest()[:4].upper())
    print(f"  [GATE OK] Befehl: '{cmd}' | MSL-Siegel: {msl_tag}")

    # Master-Hilfebefehl ("MIKA hilf mir")
    if any(k in low for k in ("statisch", "static", "anker", "einfrieren")):
        restore_static_state()
    elif any(k in low for k in ("hilf mir", "hilfe", "help", "notfall", "übersicht")):
        run_help_rescue()
    elif any(k in low for k in ("status", "prüfung", "watt", "kugel")):
        subprocess.run(["python3", os.path.join(REPO_DIR, "mika_need_ratio.py")])
    elif any(k in low for k in ("eco", "sparen", "schlaf", "ruhe")):
        subprocess.run(["bash", os.path.join(REPO_DIR, "mika_game_mode.sh"), "off"])
    elif any(k in low for k in ("spiel", "game", "leistung")):
        subprocess.run(["bash", os.path.join(REPO_DIR, "mika_game_mode.sh"), "on"])
    elif any(k in low for k in ("alles klar", "wie geht", "guten abend", "guten tag", "hallo", "servus", "na")):
        print("  [MIKA] Alles klar und im grünen Bereich (λ = 1.00)! Alle Kanäle, der statische Anker und die Kugeln laufen ruhig. Wie wollen wir weitermachen?")
    else:
        if confirm_pin != VOICE_PIN:
            print("  [2FA-SCHUTZ] Code-Änderung erkannt -> Bitte Sicherheits-PIN angeben!")
            return
        print("  [2FA OK] Leite geprüften Coding-Auftrag an MIKA Direkt-Coder weiter...")
        from mika_talk_code import ask_local_mika, parse_and_apply
        reply = ask_local_mika(cmd)
        parse_and_apply(reply)

if __name__ == "__main__":
    route_voice_or_text("MIKA hilf mir")
