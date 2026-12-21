UNSOLVED_MYSTERIES = [
    ("1. Bewusstsein (Qualia)",     "Nervenimpulse messbar -> wie entsteht inneres Erleben?",   "Erinnert uns daran: Der Mensch bleibt einzigartig & Entscheider."),
    ("2. Ursprung des Lebens",      "Chemie (C,H,N,O,P) -> erste selbstkopierende Zelle",      "Brücke zwischen Periodensystem und lebendiger Biologie."),
    ("3. Materie vs. Antimaterie",  "Warum überlebte 1 Teilchen pro Milliarde beim Urknall?",   "Kleine Asymmetrie erzeugt unsere ganze sichtbare Welt."),
    ("4. Der Pfeil der Zeit",       "Gleichungen symmetrisch -> warum läuft Zeit vorwärts?",     "Kontrast zum zeitlosen D8-Ruhepunkt (ĤΨ = 0 | λ = 1,00)."),
    ("5. Riemann & P vs. NP",       "Verteilung der Primzahlen & Grenzen der Berechenbarkeit",   "Tiefstes Fundament unseres Primzahl-Kontinuums.")
]

def show_open_mysteries():
    print("=== 🌌❓ MIKA 5 UNGELÖSTE RÄTSEL DER MENSCHHEIT (WISSENS-GRENZEN | λ = 1,00) ===")
    for name, core, link in UNSOLVED_MYSTERIES:
        print(f"  • {name:27s} | {core:54s} -> {link}")

if __name__ == "__main__":
    show_open_mysteries()
