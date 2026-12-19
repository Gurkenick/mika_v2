import re
from mika_voice_tune import speak_mika_character

DIALECT_PATTERNS = [
    ("Bairisch / Oberbairisch (Heimat-Anker Altötting / Neuötting)",
     ("servus", "griaß", "griass", "basst", "passt scho", "pfiat", "hoamat", "oachkatzl", "fei", "gell", "schmarrn", "semmel", "radl", "ned", "net", "i mog", "mia san"),
     "Herzlicher Gruß aus Altbayern — direkt, bodenständig und familiär."),
    ("Österreichisch (Alpenraum)",
     ("leiwand", "servas", "baba", "ur ", "gschicht", "jause", "sackerl", "paradeiser", "erdäpfel"),
     "Melodischer Alpen-Regiolekt — eng verwandt mit dem Bairischen (inkl. ÖGS-Brücke)."),
    ("Schwäbisch / Alemannisch / Schweizerdeutsch",
     ("grüezi", "gruezi", "lueg", "schaffe", "gugge", "hocketse", "mädle", "bube", "ade", "salü"),
     "Alemannischer Sprachraum — bildhaft, ruhig und präzise (inkl. DSGS-Brücke)."),
    ("Rheinisch / Kölsch",
     ("kütt", "joot", "wat ", "dat ", "et ", "ming ", "ding ", "alaaf", "verzäll"),
     "Rheinische Lebensart — offen, humorvoll und verbindend."),
    ("Berlinerisch / Brandenburgisch",
     ("icke", "ick ", "jut", "det ", "wat is", "kieke", "knorke", "schnieke"),
     "Berliner Schnauze — direkt, trocken und herzlich."),
    ("Plattdeutsch / Norddeutsch",
     ("moin", "klönschnack", "lütt", "snacken", "deern", "jung", "tschüß", "tschüss"),
     "Norddeutsche Klarheit — ruhig, verlässlich und ohne viele Worte.")
]

def detect_and_bridge_dialect(text, speak=False):
    low = f" {text.lower()} "
    matches = []
    for region, markers, note in DIALECT_PATTERNS:
        hits = [m.strip() for m in markers if m in low]
        if hits:
            matches.append((region, hits, note))

    if not matches:
        res = (
            "=== 🗣️ MIKA DIALEKT- & REGIOLEKT-BRÜCKE ===\n"
            "  • Erkannter Ton : Klares Hochdeutsch (oder allgemeiner Ausdruck)\n"
            "  • Hinweis       : Sag mir gerne einen Satz auf Bairisch, Schwäbisch, Platt oder Kölsch —\n"
            "                    ich erkenne die Region und schlage die Brücke zur Gebärdensprache!"
        )
    else:
        lines = ["=== 🗣️ MIKA DIALEKT- & REGIOLEKT-BRÜCKE (HEIMAT & VERBINDUNG) ==="]
        for region, hits, note in matches:
            lines.append(f"  • Region / Dialekt : {region}")
            lines.append(f"    Erkannte Wörter  : {', '.join(hits)}")
            lines.append(f"    Kultur-Brücke    : {note}")
        res = "\n".join(lines)

    print(res)
    if speak and matches:
        speak_mika_character(tempo=0.96, text=
            f"Ich erkenne hier den Klang von {matches[0][0].split('(')[0].strip()}. "
            "Dialekte sind gelebte Heimat und verbinden Menschen miteinander."
        )
    return res

if __name__ == "__main__":
    detect_and_bridge_dialect("Servus, basst scho — mia san dahoam in der Hoamat!", speak=True)
