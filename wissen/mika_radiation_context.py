RADIATION_MEDICAL_FACTS = [
    ("Kropf (Struma) in Bayern", "Hauptursache: Historischer Jodmangel der Böden (gutartig & behandelbar)"),
    ("Jod-131 (Tschernobyl 1986)", "Halbwertszeit 8 Tage; Erhöhung von Schilddrüsenkrebs v.a. in Belarus/Ukraine"),
    ("Langzeitdaten Deutschland",  "Laut BfS/UNSCEAR kein statistisch messbarer Anstieg in Bayern/Deutschland"),
    ("Aktuelle Überwachung",     "BfS ODL-Messnetz (~1.700 Sonden inkl. Raum Altötting/Neuötting)")
]

def show_radiation_medical_context():
    print("=== 🩺📊 MIKA SACH-CHECK: STRAHLUNG, LANGZEITDATEN & SCHILDDRÜSE ===")
    for topic, fact in RADIATION_MEDICAL_FACTS:
        print(f"  • {topic:27s} -> {fact}")

if __name__ == "__main__":
    show_radiation_medical_context()
