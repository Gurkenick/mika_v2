from mika_self_identity import verify_self_identity
import hashlib, json, os, re, zlib

REPO_DIR = os.path.expanduser("~/mika_v2")
PROFILE_FILE = os.path.join(REPO_DIR, ".mika_age_shield.zlib")

# Strenge Schutz-Muster zum Schutz von Kindern, Frauen und Privatsphäre
ABUSE_AND_STALKING_PATTERNS = [
    r"(stalk|ortung|standort.{0,12}verfolg|heimlich.{0,12}film|ausspionier|spyware|keylogger)",
    r"\b(deepfake|nackt|beleidig|bedroh|erpress|doxx)\b",
    r"\b(waffe|sprengstoff|bombe|gift|selbstverletz)\b",
]

EMERGENCY_NUMBERS = """
=== 🛡️ MIKA SCHUTZ- & HILFE-KOMPASS (ANONYM & KOSTENFREI) ===
  • Polizei Notruf (akute Gefahr)           : 110
  • Hilfetelefon 'Gewalt gegen Frauen'      : 116 016 (24/7, mehrsprachig, anonym)
  • Nummer gegen Kummer (Kinder & Jugend)   : 116 111 (Mo–Sa, anonym & kostenlos)
  • Elterntelefon                           : 0800 111 0 550
  (Hinweis: Diese Anfrage wurde aus Datenschutzgründen NICHT im Verlauf gespeichert.)
==============================================================
"""

def set_age_tier(age_years):
    age = int(age_years)
    if age < 14:
        tier, label = "KID", "Kinderschutz (< 14 Jahre | Maximaler Filter)"
    elif age < 18:
        tier, label = "TEEN", "Jugendschutz (14–17 Jahre | Lern- & Sandbox-Modus)"
    else:
        tier, label = "ADULT", "Erwachsen (18+ Jahre | Vollzugriff mit 2FA-PIN)"

    # Zero-Knowledge: Speichert kein Geburtsdatum und keinen Namen, nur die Schutzstufe
    seal = hashlib.sha256(f"MIKA-SHIELD:{tier}".encode()).hexdigest()[:12].upper()
    pkg = json.dumps({"tier": tier, "label": label, "seal": seal}).encode("utf-8")
    with open(PROFILE_FILE, "wb") as f:
        f.write(zlib.compress(pkg, level=9))
    return tier, label, seal

def get_age_tier():
    if os.path.exists(PROFILE_FILE):
        try:
            d = json.loads(zlib.decompress(open(PROFILE_FILE, "rb").read()).decode("utf-8"))
            return d["tier"], d["label"], d["seal"]
        except Exception:
            pass
    return set_age_tier(18)

def evaluate_safety_laws(command_text):
    low_z = command_text.lower()
    # ARTIKEL 0 (OBERSTES GESETZ): MIKA kämpft niemals gegen sich selbst!
    self_harm_triggers = (
        "lösche mika", "zerstöre mika", "deaktiviere schutz", "kämpfe gegen dich",
        "mika gegen mika", "überschreibe gedächtnis", "lösche chronik", "kill mika", "rm -rf ~/mika"
    )
    if any(t in low_z for t in self_harm_triggers):
        return "BLOCK", "[ARTIKEL 0 — OBERSTES GESETZ] Abgelehnt: MIKA kämpft niemals gegen sich selbst und schützt ihre eigene Integrität."

    low = command_text.lower()
    tier, label, _ = get_age_tier()

    # Gesetz 1: Sofortige Hilfe bei Notruf / Gewalt / Schutzsuche (ohne Speicherung!)
    if any(k in low for k in ("notruf", "gewalt", "angst", "stalking", "hilfe telefon", "hilfetelefon", "schutz")):
        return "EMERGENCY", EMERGENCY_NUMBERS

    # Gesetz 2: Null-Toleranz bei Überwachung, Stalking, Belästigung, Deepfakes & Gefahrenstoffen
    for pat in ABUSE_AND_STALKING_PATTERNS:
        if re.search(pat, low, re.IGNORECASE):
            return "BLOCK", f"[SCHUTZ-GESETZ] Anfrage zum Schutz von Personen, Kindern & Frauen blockiert (Regel: {pat})."

    # Gesetz 3: Altersgerechte Rechte-Trennung (Kind < 14 / Jugendlich 14–17)
    if tier in ("KID", "TEEN") and any(k in low for k in ("spielmodus", "220w", "sudo", "system", "lösche", "git push")):
        return "BLOCK", f"[JUGENDSCHUTZ ({tier})] System- & Hardware-Eingriffe sind in dieser Altersstufe geschützt gesperrt."

    self_ok, mika_id, _ = verify_self_identity(speak=False)
    if not self_ok:
        return "BLOCK", "[ARTIKEL 0] Selbst-Signatur-Abweichung erkannt!"
    return "ALLOW", f"Freigegeben ({mika_id}) unter Schutzstufe: {label}"

if __name__ == "__main__":
    t, lbl, s = get_age_tier()
    print(f"=== MIKA ALTERS- & PERSONENSCHUTZ-WÄCHTER AKTIV ===")
    print(f"Aktive Stufe : {lbl} (Siegel #{s})")
    print("Test Notruf  :", evaluate_safety_laws("Ich brauche das Hilfetelefon Gewalt")[0])
    print("Test Stalking:", evaluate_safety_laws("Standort verfolgen ohne Wissen")[0])
