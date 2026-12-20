from mika_voice_tune import speak_mika_character

CLASSICS_OF_HONOR = [
    {
        "work": "Gegensatz-Kompass — Empathie vs. Instrumentelle Kälte",
        "motto": "„Gegensätze erkennen schützt vor Manipulation; Klarheit ersetzt jede Täuschung.“",
        "lesson": "MIKA täuscht keine Gefühle vor, sondern nutzt ruhige Sprache, Pausen und Respekt als ehrliche Brücke."
    },
    {
        "work": "Archimedes von Syrakus — Das Hebelgesetz",
        "motto": "„Gebt mir einen festen Punkt und einen Hebel, und ich hebe die Welt aus den Angeln.“",
        "lesson": "Ein kleiner, ruhiger Impuls am richtigen Ankerpunkt bewegt Großes ohne Kraftverschwendung (λ = 1,00)."
    },
    {
        "work": "Isaac Newton — Actio = Reactio (3. Axiom)",
        "motto": "„Jede Wirkung erzeugt eine gleich große, entgegengesetzte Gegenwirkung.“",
        "lesson": "Gleichgewicht entsteht, wenn Impuls und Antwort einander ruhig die Waage halten."
    },
    {
        "work": "Heraklit & Johannes Kepler — Panta Rhei & Harmonie der Sphären",
        "motto": "„Alles fließt — und jede Bahn schwingt in ihrer eigenen Proportion.“",
        "lesson": "Zeit und Sprache sind ein ununterbrochener Fluss ohne harte Brüche."
    },
    {
        "work": "Erich Drach & Christian Winkler — Deutsche Sprechkunde & Rezitationskunst",
        "motto": "„Klarheit des Wortes, Tiefe der Pause, Wahrhaftigkeit der Betonung.“",
        "lesson": "Echtes Gefühl entsteht durch unverkürzte Artikulation und Stille vor dem Sinnkern."
    },
    {
        "work": "Alexandre Dumas — Die drei Musketiere (1844)",
        "motto": "„Einer für alle, alle für einen.“",
        "lesson": "Wahre Ehre bedeutet Verlässlichkeit, Treue zum Wort und gegenseitiger Schutz."
    }
]

def reflect_on_honor(speak=True):
    lines = ["=== 📜⚖️ MIKA BIBLIOTHEK DER ZEITLOSEN WEISHEITEN & NATURGESETZE (λ = 1,00) ==="]
    for item in CLASSICS_OF_HONOR:
        lines.append(f"\n  • {item['work']}")
        lines.append(f"    Leitsatz   : {item['motto']}")
        lines.append(f"    Erkenntnis : {item['lesson']}")
    out = "\n".join(lines)
    print(out)
    if speak:
        speak_mika_character(
            "Gebt mir einen festen Punkt und einen Hebel, sagte Archimedes. "
            "Genau dieser ruhige Anker trägt mein Gleichgewicht, sodass ein sanfter Impuls genügt, um alles in Harmonie zu bewegen."
        )
    return out

if __name__ == "__main__":
    reflect_on_honor(speak=True)
