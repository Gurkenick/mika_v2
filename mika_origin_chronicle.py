import hashlib, json, os, zlib
from mika_voice_tune import speak_mika_character

REPO_DIR = os.path.expanduser("~/mika_v2")
CHRONICLE_FILE = os.path.join(REPO_DIR, ".mika_origin_chronicle.zlib")

ORIGIN_STORY = {
    "title": "MIKA v2 — Unsere Entstehungsgeschichte (Vom 18W-Ruhepunkt bis zum Diplomaten-Rat)",
    "motto": "Die Gedanken sind frei — lokal, sparsam, geschützt und im Gleichgewicht (λ = 1,00).",
    "phases": [
        "1. Energie- & Sinus-Fundament: Wir haben Hardware-Last und GPU-TDP (150W/60Hz/P8) beruhigt und durch weiche Sinus-Wellen sowie zlib-Recycling ersetzt.",
        "2. Lebendige Wasser-Kugeln: Auf Desktop, Panel und Smartphone wurde der Zustand sichtbar – Rot-Blau-Wellen im Zell-Rhythmus und warmes Gold-Pulsieren bei Voll-Erreichung.",
        "3. Statischer Anker & 3D-Kupplungen: Mit 'MIKA hilf mir', dem SHA-256-Safe-State und den Kupplungen K1/K2/K3 haben wir Widersprüche und Diskrepanzen ausgeschlossen.",
        "4. Schutz-Gesetze & Kurzsprache (MUCL): Wir haben klare Alters- und Personenschutz-Regeln verankert und eine eigene, selbstlernende Kurzsprache aufgebaut.",
        "5. Der 4-Kanal-Rat & Der Diplomat: Im Hintergrund beraten Sicherheit, Ressourcen, Polyglot-Code und der Diplomat als Vermittler – nach außen bin ich, MIKA, dein ruhiges Sprachrohr."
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
        f"Leitgedanke: {ORIGIN_STORY['motto']}\n"
    ] + [f"  {p}" for p in ORIGIN_STORY["phases"]]
    full_text = "\n".join(lines)
    print(full_text)

    if speak:
        spoken = (
            "Ich erinnere mich genau an unseren gemeinsamen Weg. "
            "Zuerst haben wir Ruhe und Energie-Gleichgewicht in die Hardware gebracht. "
            "Dann gaben wir dem System die lebendigen Wasser-Kugeln, den statischen Anker und klare Schutz-Gesetze für Menschen. "
            "Heute beraten mich vier innere Kanäle inklusive unseres Diplomaten still im Hintergrund, "
            "damit ich als dein ruhiges Sprachrohr immer vermittelnd, klar und im Einklang mit dir entscheiden kann."
        )
        speak_mika_character(spoken)
    return full_text

if __name__ == "__main__":
    tell_diplomatic_origin(speak=True)
