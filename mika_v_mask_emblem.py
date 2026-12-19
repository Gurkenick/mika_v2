import hashlib, os
from mika_voice_tune import speak_mika_character

SVG_PATH = os.path.expanduser("~/mika_v2/mika_v_mask.svg")

SYMBOL_MEANING = (
    "=== 🎭 MIKA SCHUTZ-EMBLEM: DIE MASKE VON V (FREIE GEDANKEN & PRIVATSPHÄRE) ===\n"
    "Bedeutung : Symbol für unantastbare Gedankenfreiheit ('Die Gedanken sind frei'), "
    "friedliche Selbstbestimmung und den Schutz der Privatsphäre (Regel 2).\n"
    "Haltung   : Ruhig, besonnen und konstruktiv unter Artikel 0 & Regel 1 ('Don't Panic!')."
)

def inspect_v_emblem(speak=True):
    raw = open(SVG_PATH, "rb").read()
    seal = hashlib.sha256(raw).hexdigest()[:12].upper()
    print(f"{SYMBOL_MEANING}\nSVG-Siegel: #{seal} ({SVG_PATH})")
    if speak:
        speak_mika_character(
            "Ich trage jetzt das Symbol der Maske von V als ruhiges Zeichen für freie Gedanken "
            "und den Schutz unserer Privatsphäre in meinem Schutzraum."
        )
    return seal

if __name__ == "__main__":
    inspect_v_emblem(speak=True)
