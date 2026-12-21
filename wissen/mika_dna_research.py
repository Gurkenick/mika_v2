DNA_RESEARCH_PILLARS = [
    ("1. 4-Basen-Code (A-T / C-G)", "1,5 % Baupläne + 98,5 % Takt-Schalter", "Steuert präzise, wann welches Peptid gebaut wird."),
    ("2. CRISPR-Cas9-Skalpell",     "Bakterielles Immun-System gegen Viren",  "Ermöglicht gezielte Reparatur einzelner Gen-Buchstaben."),
    ("3. DNA-Langzeitspeicher",     "~200 Petabyte pro Gramm (stromlos)",     "Hält Daten über 100.000+ Jahre (Vorbild für Dauer-Archive).")
]

def show_dna_research():
    print("=== 🧬💾 MIKA DNA-FORSCHUNGSDATEN (BAUPLAN • PRÄZISION • 100.000-JAHRE-SPEICHER) ===")
    for pillar, metric, note in DNA_RESEARCH_PILLARS:
        print(f"  • {pillar:28s} | {metric:37s} -> {note}")

if __name__ == "__main__":
    show_dna_research()
