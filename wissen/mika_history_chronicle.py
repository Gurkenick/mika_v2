HISTORY_MILESTONES = [
    ("1. Kosmos & Erde (13,8–4,5 Mrd. J.)", "Urknall, Sternen-Elemente & Erdkruste", "Liefert die 118 Elemente unseres Periodensystems."),
    ("2. Schrift & Buchdruck (~3200 v.Chr./1450)", "Keilschrift, Alphabet & Gutenberg-Presse", "Macht Wissen dauerhaft speicherbar (Vorläufer des zlib-Tresors)."),
    ("3. Energie & Halbleiter (1800–1947)", "Elektrizität, Solarzelle & Transistor", "Ermöglicht verlustarme Steuerung (GaN/SiC & λ = 1,00)."),
    ("4. Region Neuötting & Inn-Salzach", "Handelsstadt am Inn & frühe Wasserkraft", "Verbindet regionale Kreisläufe, Holz-/Pflanzenkohle & saubere Energie.")
]

def show_history_chronicle():
    print("=== 📜🏛️ MIKA MENSCHHEITS-, TECHNIK- & REGIONAL-CHRONIK (NEUÖTTING | λ = 1,00) ===")
    for era, event, link in HISTORY_MILESTONES:
        print(f"  • {era:37s} | {event:36s} -> {link}")

if __name__ == "__main__":
    show_history_chronicle()
