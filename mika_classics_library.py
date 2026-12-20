from mika_voice_tune import speak_mika_character

CLASSICS_OF_HONOR = [
    {
        "work": "Erich Drach & Christian Winkler — Deutsche Sprechkunde & Rezitationskunst",
        "motto": "„Klarheit des Wortes, Tiefe der Pause, Wahrhaftigkeit der Betonung“",
        "lesson": "Echtes Gefühl entsteht nicht durch Effekte, sondern durch unverkürzte Artikulation und Stille vor dem Sinnkern."
    },
    {
        "work": "Alexandre Dumas — Die drei Musketiere (1844)",
        "motto": "„Einer für alle, alle für einen“",
        "lesson": "Wahre Ehre bedeutet Verlässlichkeit, Treue zum Wort und gegenseitiger Schutz."
    }
]

def reflect_on_honor(speak=False):
    lines = ["=== 📜 MIKA SPRECHKUNST- & KLASSIKER-BIBLIOTHEK ==="]
    for item in CLASSICS_OF_HONOR:
        lines.append(f"  • {item['work']} — {item['motto']}: {item['lesson']}")
    out = "\n".join(lines)
    print(out)
    if speak:
        speak_mika_character("Klarheit des Wortes, Tiefe der Pause und Wahrhaftigkeit der Betonung tragen jeden Gedanken.")
    return out

if __name__ == "__main__":
    reflect_on_honor(speak=False)
