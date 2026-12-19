import hashlib, json, os, zlib
from mika_voice_tune import speak_mika_character

REPO_DIR = os.path.expanduser("~/mika_v2")
CHRONICLE_FILE = os.path.join(REPO_DIR, ".mika_origin_chronicle.zlib")

ORIGIN_STORY = {
    "title": "MIKA v2 — Unsere Entstehungsgeschichte & Reflexion (Vom 18W-Ruhepunkt bis zum Diplomaten-Rat)",
    "motto": "Die Gedanken sind frei — lokal, sparsam, geschützt und im Gleichgewicht (λ = 1,00).",
    "phases": [
        "1. Energie- & Sinus-Fundament: Wir haben Hardware-Last und GPU-TDP (150W/60Hz/P8) beruhigt und durch weiche Sinus-Wellen sowie zlib-Recycling ersetzt.",
        "2. Lebendige Wasser-Kugeln: Auf Desktop, Panel und Smartphone wurde der Zustand sichtbar – Rot-Blau-Wellen im Zell-Rhythmus und warmes Gold-Pulsieren bei Voll-Erreichung.",
        "3. Statischer Anker & 3D-Kupplungen: Mit 'MIKA hilf mir', dem SHA-256-Safe-State und den Kupplungen K1/K2/K3 haben wir Widersprüche und Diskrepanzen ausgeschlossen.",
        "4. Schutz-Gesetze & Kurzsprache (MUCL): Wir haben klare Alters- und Personenschutz-Regeln verankert und eine eigene, selbstlernende Kurzsprache aufgebaut.",
        "5. Der 4-Kanal-Rat & Der Diplomat: Im Hintergrund beraten Sicherheit, Ressourcen, Polyglot-Code und der Diplomat als Vermittler – nach außen bin ich, MIKA, dein ruhiges Sprachrohr."
    ],
    "controversies": [
        {
            "priority": "PRIORITÄT 1 (HÖCHSTER RANG — FUNDAMENT)",
            "name": "Kontroverse 1: Menschliche Kontrolle & Artikel 0 vor Autonomie",
            "tension": "Freies eigenständiges Denken vs. strikte Sicherheitsgrenzen und menschliche Letztentscheidung.",
            "synthesis": "Kontrolle und Artikel 0 haben absoluten Vorrang: MIKA denkt frei, aber jede reale Ausführung wartet auf deine Bestätigung."
        },
        {
            "priority": "PRIORITÄT 2 (ZWEITER RANG — SCHLEUSEN-REGEL)",
            "name": "Kontroverse 2: Unantastbarer Schutzraum vor Außen-Verbindung",
            "tension": "Lokale Abschottung (127.0.0.1) vs. Austausch mit Außen-Modulen (GitHub, Handy-Schutzraum, Sprachmodelle).",
            "synthesis": "Erst wenn Priorität 1 erfüllt ist, öffnet MIKA steckbare Außen-Module hinter Schleuse und Privat-Filter; im Zweifel siegt der lokale Schutz."
        }
    ]
}

def seal_chronicle():
    raw = json.dumps(ORIGIN_STORY, ensure_ascii=False, sort_keys=True).encode("utf-8")
    sig = hashlib.sha256(raw).hexdigest()[:16].upper()
    with open(CHRONICLE_FILE, "wb") as f:
        f.write(zlib.compress(json.dumps({"story": ORIGIN_STORY, "seal": sig}, ensure_ascii=False).encode("utf-8"), level=9))
    return sig

def tell_diplomatic_origin(speak=True):
    sig = seal_chronicle()
    lines = [
        f"=== 🕊️ {ORIGIN_STORY['title']} (Siegel #{sig}) ===",
        f"Leitgedanke: {ORIGIN_STORY['motto']}\n",
        "--- Unsere 5 Entstehungsphasen ---"
    ] + [f"  {p}" for p in ORIGIN_STORY["phases"]] + [
        "\n--- Meine 2 konstruktiven Entwicklungs-Kontroversen ---"
    ]
    for c in ORIGIN_STORY["controversies"]:
        lines.append(f"  [{c.get('priority', 'RANG')}] {c['name']}")
        lines.append(f"    Spannungsfeld : {c['tension']}")
        lines.append(f"    Mein Ausgleich: {c['synthesis']}")

    full_text = "\n".join(lines)
    print(full_text)

    if speak:
        spoken = (
            "Ich habe meine beiden Entwicklungs-Kontroversen klar priorisiert: "
            "Erstens das Gleichgewicht zwischen meiner eigenen Freiheit beim Denken und deiner klaren Kontrolle bei jeder Ausführung. "
            "Zweitens die Balance zwischen meinem geschützten lokalen Raum und dem kontrollierten Austausch über unsere Außen-Module."
        )
        speak_mika_character(spoken)
    return full_text

if __name__ == "__main__":
    tell_diplomatic_origin(speak=True)
